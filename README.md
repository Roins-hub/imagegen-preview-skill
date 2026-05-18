# imagegen-preview

Codex skill for generating preview images through a third-party OpenAI-compatible Image API relay. It reads a local env text file, sets `OPENAI_API_KEY` and `OPENAI_BASE_URL` only for the child process, then reuses the installed system `imagegen` CLI to call `gpt-image-2`.

中文说明见 [README-Zh.md](README-Zh.md).

## What It Does

- Parses flexible `env.txt` files with relay URL, API key, image model, and output path.
- Uses external `gpt-image-2` by default.
- Saves generated images to the configured output folder.
- Redacts the API key from logs and output.
- Avoids one-off SDK scripts by calling Codex's bundled imagegen CLI.

## Install

Copy this folder into your Codex skills directory:

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\imagegen-preview"
```

Restart Codex or start a new session so the skill list refreshes.

## Env File

Create an env file such as `image-gen-env.txt`:

```text
OPENAI_BASE_URL=https://your-relay.example.com/v1
OPENAI_API_KEY=YOUR_API_KEY_HERE
image-model=gpt-image-2
out-path=C:\Users\15875\Downloads
```

The parser also accepts `url`, `base_url`, `key`, `api_key`, `model`, `image_model`, `out_path`, and `output_dir`. If the base URL does not end with `/v1`, the helper appends `/v1`.

Do not commit real env files or API keys.

## Usage

From Codex, ask:

```text
Use $imagegen-preview with C:\Users\15875\Downloads\image-gen-env.txt to generate a sunrise over the ocean.
```

You can also run the helper directly:

```powershell
python "$env:USERPROFILE\.codex\skills\imagegen-preview\scripts\generate_preview.py" `
  --env "C:\Users\15875\Downloads\image-gen-env.txt" `
  --prompt "A serene sunrise emerging from the ocean horizon, photorealistic landscape photography, no text, no watermark" `
  --slug "sunrise-over-ocean" `
  --size 1536x1024 `
  --quality high `
  --force
```

## Requirements

- Python 3.10+
- OpenAI Python SDK available in the active Python environment
- Existing Codex system `imagegen` skill installed at `.codex\skills\.system\imagegen`
- A third-party OpenAI-compatible relay that supports the Images API

## Files

- `SKILL.md`: Codex skill instructions.
- `scripts/generate_preview.py`: Helper that parses env files and invokes the bundled imagegen CLI.
- `references/env-format.md`: Supported env file formats.
- `agents/openai.yaml`: Codex UI metadata.
