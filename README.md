# grokbot

## 可复用技能

- [using-local-models](.agents/skills/using-local-models/SKILL.md)：检查、安装并使用本地 Ollama 模型的技能包，支持代码、截图、文档和本地检索。
- [building-apps-from-references](.agents/skills/building-apps-from-references/SKILL.md)：根据截图、公开页面、设计稿或有授权的开源项目，开发并验证自己的 App。
- [工具与技能包清单](.agents/skills/building-apps-from-references/references/tools.md)：GitHub 上相关工具的对比和安装方式。

使用示例：

```text
使用 building-apps-from-references，根据这些截图开发一个轻量的 iOS OCR 工具，
支持拍摄或导入图片、识别文字、编辑和复制，最后编译并验证。
```

复制到其他项目时，复制整个 `.agents/skills/building-apps-from-references/` 目录。Cursor 和 Codex 可从项目的 `.agents/skills/` 读取；Cursor 也可使用 `.cursor/skills/`，Claude Code 可使用 `.claude/skills/`。
