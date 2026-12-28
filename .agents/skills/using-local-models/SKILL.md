---
name: using-local-models
description: Use when deploying, checking, or using local models with Ollama, including 本地模型、离线模型、本地部署、本地文档问答、本地 OCR、本地代码生成，以及为本地模型补充技能包。
---

# 部署和使用本地模型技能包

Ollama 本身不会自动读取 `SKILL.md`。本技能包附带一个只依赖 Python 3.9+ 标准库的命令行工具，把简短的任务说明和用户资料发送给本机 `127.0.0.1:11434` 上的 Ollama。

以下路径相对于本文件所在目录。将 `LOCAL_AI` 设为该目录下 `scripts/local_ai.py` 的绝对路径。

## 检查和部署

1. 运行只读检查：

   ```bash
   python3 "$LOCAL_AI" doctor
   ```

2. Ollama 未安装时，从 [Ollama 官方下载页](https://ollama.com/download) 安装。已安装但服务未启动时，在 macOS 上打开 Ollama 应用，或运行 `ollama serve`。
3. 根据 `doctor` 报告的内存、磁盘和模型能力选择已有模型。需要下载新模型时，先确认模型大小和用户授权。保持服务只监听本机地址。
4. 安装技能包。先预览，再执行：

   ```bash
   python3 scripts/install.py --dry-run
   python3 scripts/install.py
   ```

   默认安装到 `~/.agents/skills/using-local-models/`。用 `--dest` 指定其他技能目录。已有不同内容时安装程序会停止；`--update` 会先备份再更新。
5. 运行一个实际任务验证。完成后如需释放内存，运行 `ollama stop <模型名>`。

## 运行技能

| 技能 | 用途 | 优先使用的模型 |
| --- | --- | --- |
| `deploy` | 本地模型部署和故障排查 | `gemma4:12b-mlx` |
| `app` | 根据截图或需求规划、开发轻量 App | `gemma4:12b-mlx` |
| `code` | 编写、解释和审查代码 | `deepseek-coder-v2:16b` |
| `document` | 文档总结、翻译、图片理解 | `gemma4:12b-mlx` |
| `search` | 根据检索片段回答 | `gemma4:12b-mlx` |
| `rust` | 将已有源码迁移到 Rust | `deepseek-coder-v2:16b` |

首选模型不存在时，工具会选择其他支持所需能力的本地模型。可用 `--model` 指定模型。工具拒绝使用 Ollama 云端模型，也不会自动切换到云端服务。

```bash
python3 "$LOCAL_AI" list
python3 "$LOCAL_AI" run code "用 Python 写一个函数，合并两个有序列表"
python3 "$LOCAL_AI" run app "根据截图规划一个轻量 iOS App" --image /path/to/screen.png
python3 "$LOCAL_AI" run document "总结这份文档" --file /path/to/notes.docx
python3 "$LOCAL_AI" extract /path/to/scan.pdf
python3 "$LOCAL_AI" search /path/to/documents "退款期限是多久" --answer
```

## 限制和排查

- 每次请求使用 8192 tokens 上下文，其中 2048 留给输出。输入过长时工具会报错；拆分文件或使用 `search`。
- `search` 每次只检索用户指定的路径，使用本地嵌入模型，不保存索引。最多处理 500 个片段。
- 支持 UTF-8 文本、常见源代码、DOCX 和含文字的 PDF。macOS 上可用系统 PDFKit 读取 PDF，用 Swift 和 Vision 做图片 OCR；其他系统可使用 `pdftotext` 和 Tesseract。
- 工具只生成回答，不执行模型生成的代码。需要修改项目或编译时，由调用它的 Agent 在用户授权范围内完成并验证。
- 模型输出被截断时，缩小任务范围后重试。内存不足时停止其他已加载模型，或换用较小模型。
- 需要完整的 App 开发流程且当前 Agent 能操作项目时，使用 `building-apps-from-references` 技能。
