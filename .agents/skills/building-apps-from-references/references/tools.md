# 工具与技能包清单

数据来自 2026-12-28 的 GitHub 仓库信息和各项目 README。推荐依据是与轻量 App 开发的匹配程度、能否接入编码 Agent、许可证、维护情况和上手成本。本次核对了文档和部分技能源码，未对所有工具做生成效果的横向实测。Star 数会变化。

## 默认组合

| 优先级 | 项目 | Stars | 许可证 | 输入 → 输出 | 适用场景与限制 | 本仓库收录情况 |
| --- | --- | --- | --- | --- | --- | --- |
| 首选 | [Jakeschincariol/replica-skill](https://github.com/Jakeschincariol/replica-skill) | 13,112 | MIT | 截图、公开页面、商店介绍 → 功能说明、架构、设计、实现和测试流程 | 最适合完整复刻一个轻量 App 的功能。上游共 11 个技能，附带功能对比和截图对比脚本；本身是指导 Agent 的 Markdown，需要 Agent 编写代码 | 已收录 9 个开发阶段技能，见 `../vendor/replica/` |
| 首选 | [twostraws/SwiftUI-Agent-Skill](https://github.com/twostraws/SwiftUI-Agent-Skill) | 6,835 | MIT | 功能说明 → SwiftUI 实现指导 | iOS 原生开发；README 标注面向 iOS 26+、Swift 6.4+，内置技能对新应用采用更新的默认版本，使用时按项目的最低系统版本调整 | 已收录 `../vendor/swiftui/swiftui-pro/` |
| 首选 | [expo/skills](https://github.com/expo/skills) | 4,475 | MIT | 功能说明或 Web 项目 → Expo 应用指导 | 同时发布 iOS 和 Android 的官方技能包 | 已收录 8 个，见 `../vendor/expo/` |
| 首选 | [JCodesMore/ai-website-cloner-template](https://github.com/JCodesMore/ai-website-cloner-template) | 41,580 | MIT | 网址 → Next.js + TypeScript + Tailwind 项目 | 网站迁移最直接，一条 `/clone-website` 命令启动；需要 Node.js 24+。会提取原站素材，适合自己的网站或已获授权的网站 | 已收录技能 `../vendor/website/clone-website/`；完整模板需另建项目 |
| 首选 | [microsoft/playwright](https://github.com/microsoft/playwright) | 103,642 | Apache-2.0 | Web 应用 → 端到端测试和截图 | 验证 Web 交互、桌面和移动端布局 | 按需安装 |
| 推荐 | [abi/screenshot-to-code](https://github.com/abi/screenshot-to-code) | 81,957 | MIT | 截图、设计稿、录屏 → HTML、React、Vue、Bootstrap、Ionic | 快速做 Web 界面原型；本地运行需要模型 API 密钥，生成结果仍需补充完整业务逻辑 | 外部工具 |

## 按需使用

| 项目 | Stars | 许可证 | 用途与限制 |
| --- | --- | --- | --- |
| [daveebbelaar/bama](https://github.com/daveebbelaar/bama) | 2,375 | MIT | 21 个技能，从参考 App 开发原生 macOS 应用；需要 macOS 26+ 和 Xcode 26+ |
| [AvdLee/SwiftUI-Agent-Skill](https://github.com/AvdLee/SwiftUI-Agent-Skill) | 4,000 | MIT | SwiftUI 状态管理、性能和代码审查；与 twostraws 的技能功能有重叠，选一个作为主要参考即可 |
| [signerlabs/ShipSwift](https://github.com/signerlabs/ShipSwift) | 3,317 | MIT | SwiftUI 组件库及配套技能，适合复用动画、图表等模块；要求 iOS 18+ |
| [Birkenpapier/ai-app-cloner](https://github.com/Birkenpapier/ai-app-cloner) | 33 | MIT | 从一组手机截图生成 Expo 应用，并循环截图对比；社区较小，上游说明目前只完整验证过 Claude Code，默认没有后端 |
| [firecrawl/open-lovable](https://github.com/firecrawl/open-lovable) | 29,122 | MIT | 根据网站内容对话生成 React 应用；需要 Firecrawl、模型 API 和 Vercel 或 E2B 沙箱 |
| [figma/mcp-server-guide](https://github.com/figma/mcp-server-guide) | 2,669 | GitHub 未识别出标准许可证 | 从 Figma 设计稿生成代码，包含 SwiftUI 和 React 相关技能；需要 Figma 账号，使用受套餐额度限制 |
| [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) | 19,089 | Apache-2.0 | 配合 Stitch MCP 生成设计并转换为 React 或 React Native；依赖 Stitch 服务 |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 173,870 | MIT | 为新产品设计独立的界面风格和设计系统 |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | 131,726 | Apache-2.0 | 审查和打磨已有界面，检查可访问性和响应式布局 |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | 41,550 | Apache-2.0 | 让 Agent 操作浏览器、查看公开页面；需要 Node.js 20+ |
| [albertirgi/replica](https://github.com/albertirgi/replica) | 195 | MIT | 对 Web 界面的布局、样式、像素和动效评分；不支持原生移动端 |
| [leigest519/ScreenCoder](https://github.com/leigest519/ScreenCoder) | 3,024 | Apache-2.0 | 将界面截图转换为 HTML/CSS，适合单页原型 |

## 安装外部工具

默认流程使用已内置的技能即可。需要额外工具时，只安装当前任务需要的一个，并先查看上游说明。

```bash
# macOS 应用
npx skills@latest add daveebbelaar/bama

# 创建自己的网站迁移项目
git clone https://github.com/JCodesMore/ai-website-cloner-template.git my-website

# 在已有 Web 项目中安装 Playwright
npm init playwright@latest
```

Playwright MCP 配置：

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@latest"]
    }
  }
}
```

## 内置内容与更新

`../vendor/sources.json` 记录了每个上游仓库的 commit、原始路径、许可证和文件 SHA-256。各分组目录保留了上游 `LICENSE`。

Replica 未收录 `replica-launch` 和 `replica-deploy`，因为发布和部署取决于具体项目及用户授权。

更新内置技能时：

1. 从上游官方仓库获取新版本，审查变更，尤其是脚本和安装步骤。
2. 替换对应目录，保留许可证和原有目录结构。
3. 更新 `sources.json` 中的 commit 和 SHA-256，以及本文件中的对比信息。
4. 检查主技能中的链接，并运行相关脚本的帮助命令。
