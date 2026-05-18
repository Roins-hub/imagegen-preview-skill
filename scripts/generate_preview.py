#!/usr/bin/env python3
"""Generate an image preview through a third-party OpenAI-compatible env file."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Dict, Iterable, Optional


FIELD_ALIASES = {
    "api_key": ["OPENAI_API_KEY", "api_key", "apikey", "key"],
    "base_url": ["OPENAI_BASE_URL", "base_url", "base-url", "url"],
    "model": ["image-model", "image_model", "model"],
    "out_path": ["out-path", "out_path", "output_dir", "output-folder"],
}


def _die(message: str) -> None:
    print(f"Error: {message}", file=sys.stderr)
    raise SystemExit(1)


def _read_env_text(path: Path) -> str:
    if not path.exists():
        _die(f"env file not found: {path}")
    return path.read_text(encoding="utf-8-sig")


def _strip_value(value: str) -> str:
    value = value.strip()
    value = value.rstrip(",")
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        value = value[1:-1]
    return value.strip()


def _patterns_for_key(key: str) -> Iterable[re.Pattern[str]]:
    escaped = re.escape(key)
    yield re.compile(rf'(?i)(?<![A-Za-z0-9_-])"{escaped}"\s*[\]:=]+\s*"([^"]+)"')
    yield re.compile(rf"(?i)(?<![A-Za-z0-9_-])'{escaped}'\s*[\]:=]+\s*'([^']+)'")
    yield re.compile(rf"(?im)^\s*{escaped}\s*=\s*(.+?)\s*$")
    yield re.compile(rf"(?i)(?<![A-Za-z0-9_-]){escaped}\s*[\]:=]+\s*([^,\r\n}}]+)")


def _find_value(text: str, keys: Iterable[str]) -> Optional[str]:
    for key in keys:
        for pattern in _patterns_for_key(key):
            match = pattern.search(text)
            if match:
                return _strip_value(match.group(1))
    return None


def parse_env_file(path: Path) -> Dict[str, str]:
    text = _read_env_text(path)
    parsed: Dict[str, str] = {}
    for canonical, aliases in FIELD_ALIASES.items():
        value = _find_value(text, aliases)
        if value:
            parsed[canonical] = value
    return parsed


def normalize_base_url(url: str) -> str:
    url = url.strip().rstrip("/")
    if not re.search(r"/v1$", url):
        url = f"{url}/v1"
    return url


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "image-preview"


def default_codex_home() -> Path:
    env_home = os.environ.get("CODEX_HOME")
    if env_home:
        return Path(env_home)
    return Path.home() / ".codex"


def build_prompt(raw: str) -> str:
    if any(label in raw for label in ("Use case:", "Primary request:", "Asset type:")):
        return raw
    return (
        "Use case: photorealistic-natural. "
        "Asset type: standalone image preview. "
        f"Primary request: {raw}. "
        "Style/medium: high-quality photorealistic image. "
        "Composition/framing: polished, balanced composition. "
        "Lighting/mood: natural, visually appealing lighting. "
        "Constraints: no text, no watermark, no logos unless explicitly requested."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", required=True, help="Path to env.txt with relay config.")
    parser.add_argument("--prompt", required=True, help="Image prompt or structured prompt.")
    parser.add_argument("--slug", default="", help="Output filename slug without extension.")
    parser.add_argument("--size", default="1536x1024", help="Image size, e.g. 1536x1024.")
    parser.add_argument("--quality", default="high", choices=["low", "medium", "high", "auto"])
    parser.add_argument("--output-format", default="png", choices=["png", "jpeg", "webp"])
    parser.add_argument("--force", action="store_true", help="Overwrite existing output.")
    parser.add_argument("--dry-run", action="store_true", help="Show command payload without API call.")
    args = parser.parse_args()

    env_path = Path(args.env).expanduser()
    config = parse_env_file(env_path)
    api_key = config.get("api_key")
    base_url = config.get("base_url")
    model = config.get("model", "gpt-image-2")
    out_path = config.get("out_path")

    if not api_key:
        _die("missing API key field in env file")
    if not base_url:
        _die("missing base URL field in env file")
    if not out_path:
        _die("missing output path field in env file")

    output_dir = Path(out_path).expanduser()
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{slugify(args.slug or args.prompt[:64])}.{args.output_format}"
    output_path = output_dir / filename

    image_cli = default_codex_home() / "skills" / ".system" / "imagegen" / "scripts" / "image_gen.py"
    if not image_cli.exists():
        _die(f"installed imagegen CLI not found: {image_cli}")

    child_env = os.environ.copy()
    child_env["OPENAI_API_KEY"] = api_key
    child_env["OPENAI_BASE_URL"] = normalize_base_url(base_url)

    cmd = [
        sys.executable,
        str(image_cli),
        "generate",
        "--model",
        model,
        "--prompt",
        build_prompt(args.prompt),
        "--size",
        args.size,
        "--quality",
        args.quality,
        "--output-format",
        args.output_format,
        "--out",
        str(output_path),
        "--no-augment",
    ]
    if args.force:
        cmd.append("--force")
    if args.dry_run:
        cmd.append("--dry-run")

    print(f"Model: {model}")
    print(f"Base URL: {child_env['OPENAI_BASE_URL']}")
    print(f"Output: {output_path}")
    print("API key: [redacted]")
    completed = subprocess.run(cmd, env=child_env, text=True)
    if completed.returncode != 0:
        return completed.returncode
    if not args.dry_run and not output_path.exists():
        _die(f"generation command completed but output was not found: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
