# Env File Format

`generate_preview.py` accepts common quick-note formats and does not require strict JSON.

Examples:

```text
OPENAI_BASE_URL=https://relay.example.com/v1
OPENAI_API_KEY=YOUR_API_KEY_HERE
image-model=gpt-image-2
out-path=C:\Users\15875\Downloads
```

```json
{
  "url": "https://relay.example.com",
  "key": "YOUR_API_KEY_HERE",
  "image-model": "gpt-image-2",
  "out-path": "C:\\Users\\15875\\Downloads"
}
```

Loose note-style snippets are also accepted:

```text
{"key":"YOUR_API_KEY_HERE","url":"https://relay.example.com,"image-model" = "gpt-image-2","out-path" ]= "C:\Users\15875\Downloads"}
```

Parsing rules:

- Prefer the first recognized value for each field.
- Strip surrounding quotes and trailing commas.
- Append `/v1` to base URLs that do not already end in `/v1`.
- Keep API keys out of generated output.
