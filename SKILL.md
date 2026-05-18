---
name: imagegen-preview
description: Use when generating or previewing bitmap images through a third-party OpenAI-compatible image API env file, especially env.txt files containing base_url/url, api_key/key, image-model/model, and out-path/output directory for external gpt-image-2 workflows.
---

# Imagegen Preview

## Overview

Generate a preview image with an external OpenAI-compatible image endpoint using a local env text file. This skill is for quick image generation through a third-party relay while reusing the installed `imagegen` CLI instead of writing one-off runners.

## Workflow

1. Read the user's env file path. If none is given, look for a clearly named env file in the current task context, such as `image-gen-env.txt` or `env.txt`.
2. Parse only configuration fields. Never print or quote the full API key.
3. Use `scripts/generate_preview.py` to set `OPENAI_API_KEY` and `OPENAI_BASE_URL`, then call the installed imagegen CLI at `$CODEX_HOME/skills/.system/imagegen/scripts/image_gen.py`.
4. Use `gpt-image-2` unless the env file or user explicitly names another GPT Image model.
5. Save into the env file's `out-path` unless the user gives a stronger destination. Create the directory if needed.
6. After generation, verify the output file exists and report the path, model, size, quality, and final prompt. Render the image inline when the client supports local image display.

## Env File

Supported field names are intentionally forgiving:

| Meaning | Accepted keys |
| --- | --- |
| API key | `OPENAI_API_KEY`, `api_key`, `apikey`, `key` |
| Base URL | `OPENAI_BASE_URL`, `base_url`, `base-url`, `url` |
| Model | `image-model`, `image_model`, `model` |
| Output directory | `out-path`, `out_path`, `output_dir`, `output-folder` |

The parser accepts simple `.env` lines, JSON-like snippets, and the loose hand-written format often used in quick notes. See `references/env-format.md` for examples.

If the base URL does not end in `/v1`, append `/v1` before calling the SDK. If the relay requires a different path, use the exact URL only when the user explicitly says so.

## Prompting

Convert the user's image request into a concise production prompt. Include:

- use case
- asset type
- primary request
- scene and subject
- style or medium
- composition
- lighting and mood
- constraints and avoid list

Do not add extra characters, logos, text, brands, or objects unless the user asked for them.

Default preview settings:

- `--model gpt-image-2`
- `--size 1536x1024` for landscape scenes, `1024x1536` for portrait scenes, `1024x1024` otherwise
- `--quality high` for final-looking previews, `medium` for quick previews
- `--output-format png`

## Commands

Use the bundled helper from this skill:

```powershell
python "$env:CODEX_HOME\skills\imagegen-preview\scripts\generate_preview.py" `
  --env "C:\path\to\env.txt" `
  --prompt "A serene sunrise emerging from the ocean horizon" `
  --slug "sunrise-over-ocean" `
  --size 1536x1024 `
  --quality high
```

If `CODEX_HOME` is unset on Windows, use `C:\Users\<user>\.codex`.

## Guardrails

- Do not reveal API keys in chat, logs, filenames, or final answers.
- Do not modify the installed `.system/imagegen/scripts/image_gen.py`.
- Do not create one-off SDK scripts for normal preview generation; use this skill's helper.
- Do not use `background=transparent` with `gpt-image-2`.
- If the relay fails, report the status/error summary without exposing secrets.
- If the request needs true transparent output, switch to the normal `imagegen` skill rules and ask before using a model fallback.
