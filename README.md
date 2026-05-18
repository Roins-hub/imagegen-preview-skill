# imagegen-preview

> 中文默认说明。English version can be added separately if needed.

这是一个 Codex skill，用来通过第三方 OpenAI 兼容的 Image API 中转站生成预览图片。它会读取本地 `env.txt` 配置文件，只在子进程中设置 `OPENAI_API_KEY` 和 `OPENAI_BASE_URL`，然后复用 Codex 已安装的系统 `imagegen` CLI 调用 `gpt-image-2`。

## 功能

- 解析灵活格式的 `env.txt`，支持中转站 URL、API key、图片模型和输出路径。
- 默认使用外部 `gpt-image-2` 生图。
- 将生成图片保存到配置文件指定的输出文件夹。
- 日志和输出中隐藏 API key。
- 复用 Codex 内置 `imagegen` CLI，不额外创建一次性 SDK 脚本。

## 安装

把这个文件夹复制到 Codex skills 目录：

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\imagegen-preview"
```

然后重启 Codex，或新开一个会话，让 skill 列表刷新。

## env 配置文件

创建一个类似 `image-gen-env.txt` 的文件：

```text
OPENAI_BASE_URL=https://your-relay.example.com/v1
OPENAI_API_KEY=YOUR_API_KEY_HERE
image-model=gpt-image-2
out-path=C:\Users\15875\Downloads
```

也支持这些字段名：

- 中转站地址：`url`、`base_url`、`OPENAI_BASE_URL`
- API key：`key`、`api_key`、`OPENAI_API_KEY`
- 图片模型：`model`、`image_model`、`image-model`
- 输出路径：`out_path`、`out-path`、`output_dir`

如果中转站地址没有以 `/v1` 结尾，脚本会自动补上 `/v1`。

不要把真实 env 文件或 API key 提交到 GitHub。

## 使用方式

在 Codex 中可以这样说：

```text
使用 $imagegen-preview 和 C:\Users\15875\Downloads\image-gen-env.txt 生成一张海上日出的图片。
```

也可以直接运行脚本：

```powershell
python "$env:USERPROFILE\.codex\skills\imagegen-preview\scripts\generate_preview.py" `
  --env "C:\Users\15875\Downloads\image-gen-env.txt" `
  --prompt "太阳从海面升起，写实风景摄影，没有文字，没有水印" `
  --slug "sunrise-over-ocean" `
  --size 1536x1024 `
  --quality high `
  --force
```

## 依赖

- Python 3.10+
- 当前 Python 环境中可用的 OpenAI Python SDK
- 已安装 Codex 系统 `imagegen` skill：`.codex\skills\.system\imagegen`
- 支持 Images API 的第三方 OpenAI 兼容中转站

## 文件说明

- `SKILL.md`：Codex skill 指令。
- `scripts/generate_preview.py`：解析 env 文件并调用内置 imagegen CLI 的 helper。
- `references/env-format.md`：支持的 env 文件格式说明。
- `agents/openai.yaml`：Codex UI 元数据。
