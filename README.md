<p align="center">
  <img src="assets/logo.png" width="128" height="128" alt="Short Drama Studio logo">
</p>
<h1 align="center">Short Drama Studio</h1>
<p align="center"><strong>短剧工作室 · 从一句灵感，到你想交付的那一步。</strong></p>
<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.en.md">English</a>
</p>
<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-9b8afb" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.9%2B-39c5cf" alt="Python 3.9 or newer">
  <img src="https://img.shields.io/badge/Skill_%2B_MCP-local-e18bd5" alt="Skill and local MCP">
  <a href="https://github.com/Yang9725/short-drama-studio/actions/workflows/check.yml"><img src="https://github.com/Yang9725/short-drama-studio/actions/workflows/check.yml/badge.svg" alt="Offline verification"></a>
</p>
<p align="center"><a href="#一分钟开始">开始使用</a> · <a href="#选择你的制作方式">制作方式</a> · <a href="#在哪些平台使用">平台接入</a> · <a href="INSTALL.md">AI 安装说明</a></p>

---

把编剧、导演、美术、分镜、声音、剪辑与质检的方法，装进你熟悉的 AI 工具。

**只写剧本、准备视频平台制作包，或继续生成素材并剪辑成片——由你决定。** 角色按需开启，模型由你选择，项目进度保存在本机。

## 一分钟开始

### ① 把这句话发给你的 AI

复制整段，发送到具备本地执行能力的 Agent 输入框：

```text
请读取 https://github.com/Yang9725/short-drama-studio/blob/main/INSTALL.md ，按我当前平台安装短剧工作室 Skill 和 MCP，默认使用当前平台模型；需要时我再自定义模型。请检查安装和加载结果；如需导入或当前入口不支持安装，请明确说明。
```

平台需要能读取 GitHub、运行本地命令和写入配置；部分入口需要确认、导入或重启。普通网页聊天不能据此自动安装。见[平台接入](#在哪些平台使用)。

### ② 直接使用当前平台模型

安装并加载后，当前对话模型就能按阶段完成剧本、人物设定、分镜与提示词，无需重复配置文字模型。角色按需工作，不默认开启八个独立 Agent。

想单独指定模型或调整角色开关时，对 AI 说“打开短剧工作室模型设置”。可设置默认自定义服务，也可让部分角色继续使用当前平台模型。已有自定义配置会保留。

默认安装不需要打开浏览器。只有你要求设置模型时才打开一次；重复请求不会连续弹窗。页面关闭后，可以说“重新打开短剧工作室模型设置”。

安装助手会告诉你：哪些角色使用当前对话模型、哪些已自定义或关闭，以及图片、视频、配音是否可用。你不用理解配置文件，也可以随时说“查看短剧工作室模型安排”。

<details>
<summary><strong>想换自己的模型？按这三步操作</strong></summary>

1. 对 AI 说“打开短剧工作室模型设置”，打开助手提供的本机页面。
2. 点“添加文字服务”，填写服务地址、模型名称和 API Key。三项资料从你选择的服务商控制台获取，密钥只填在设置页。
3. 想全部切换：选择默认使用“自定义 API 模型”和对应服务；只换某个角色：在该角色选择“自定义 API”和服务。最后点“保存设置”。

想恢复时，选择“当前平台模型”并保存。角色开关与图片、视频、配音服务分别设置；不会填的项目可以问助手，密钥不要发到聊天中。

</details>

**使用平台模型遵循平台自身的计费与额度，保存设置不会调用模型。** 密钥保存在本机文件或你指定的环境变量中，不上传到 GitHub；调用模型时用于连接你选择的供应商。不要把密钥发送到聊天中。

### ③ 说出你的制作需求

```text
制作一条30秒竖屏温情漫剧，两名成年角色，一个场景。
只做到视频生成前，交付剧本、人物设定、逐镜脚本、视频提示词和参考图要求。
我自己去视频平台生成。
```

## 选择你的制作方式

| 你想完成什么 | 开启哪些能力 | 获得什么 |
| :--- | :--- | :--- |
| **写一个好故事** | 编剧，以及需要的制片、审核角色 | 剧本、对白和节奏安排 |
| **去视频平台制作** | 需要的编剧、导演、美术、分镜角色 | 人物与场景设定、逐镜脚本、提示词、参考图要求 |
| **在工作室完成影片** | 所需角色 + 自配媒体服务，或导入已有素材 | 生成素材、声音、字幕和剪辑导出 |

不必一次开启全部角色。有图片模型，就使用图片生成；没有视频接口，也可以在外部平台生成后导入素材，继续制作。

```mermaid
flowchart LR
    A[一句需求] --> B[剧本与角色]
    B --> C[分镜与提示词]
    C --> D[制作包交付]
    C --> E[生成或导入素材]
    E --> F[声音 · 字幕 · 剪辑]
    F --> G[检查与影片交付]
```

## 为什么这样制作

| 能力 | 对你的帮助 |
| :--- | :--- |
| **角色按需工作** | 一个调度者按阶段加载专业方法，不默认创建八个常驻聊天 |
| **模型自由分配** | 不绑定供应商；为不同角色选择合适的文字模型 |
| **项目可以续作** | 保存镜号、参考版本、采用素材与进度，支持局部修改 |
| **程序承担重复操作** | 工具处理下载、媒体检查、转码和合成 |
| **用量如实记录** | 区分 token 与媒体费用；拿不到的用量保持未知 |

采用按需读取和文件交接以减少重复上下文；**具体节省多少 token，仍需同质量任务实测。**

## 在哪些平台使用

| 接入方式 | 平台 | 当前范围 |
| :--- | :--- | :--- |
| **提供安装适配** | WorkBuddy、Kimi Code、DeepSeek Harness、Codex、Qwen Code、iFlow、Qoder CLI、CodeBuddy CLI / IDE | 自动生成或合并对应配置；客户端连接需实际确认 |
| **导入 MCP 配置** | TRAE / TRAE CN、Cherry Studio | 提供导入材料；按客户端操作完成接入 |
| **电脑版插件包** | 豆包 | 已生成 CLI 连接器插件，尚未上架豆包商店及完成客户端验收 |

Qoder CLI 包含中国版与国际版。平台名称指对应的 Agent、CLI 或 IDE 入口，不表示同名网页聊天都支持安装。

新平台已做隔离配置检查，WorkBuddy 已验证技能列表识别；**尚未逐个平台完成真实成片验收。**

[查看完整平台参数、安装路径与验证状态 →](adapters/COMPATIBILITY.md)

## 模型与费用，由你掌握

- **文字**：默认使用当前平台会话模型；可选兼容 Chat Completions 的自定义 API，八角色可独立选择。
- **图片 / 配音**：优先使用当前会话实际可用的生成工具；也可自配兼容 Images Generations / Audio Speech 的服务或异步网关。
- **视频**：火山方舟视频任务接口，或本项目异步网关；也可导入外部生成结果。
- **收费生成**：按用户有效授权和预算推进。配置模型不会自动开始生成。

接口兼容性以所选供应商和实际型号为准。同步图片、配音与方舟视频的预算预留不能强制限制供应商扣费；最终费用以供应商账单为准。

[模型设置与接口说明 →](short-drama-studio/references/models.md)

<details>
<summary><strong>手动安装与运行要求</strong></summary>

```sh
git clone https://github.com/Yang9725/short-drama-studio.git
cd short-drama-studio
python3 install.py --platform workbuddy
```

将 `workbuddy` 换成[当前平台参数](adapters/COMPATIBILITY.md)。Python 3.9+；媒体合成另需 FFmpeg / FFprobe。带 libass 的 FFmpeg 可烧录字幕，否则提供旁挂 SRT。

GitHub 分发源码，本地 MCP 和媒体处理在使用者电脑运行，不需要为本地模式部署公网服务器。模型请求会发送到使用者配置的服务。

安装器修改配置前备份，保留其他条目；发现本地修改过的技能时停止覆盖。DeepSeek 缺少目标 profile 时只准备 CLI 与接入材料。仅支持 MCP 的客户端可先调用 `studio_guide` 读取制作方法。

设置：`~/.short-drama-studio/config.json`。密钥：本机 `secrets.json`（权限 0600）或环境变量。再次设置可对 AI 说“打开短剧工作室模型设置”。

</details>

## 当前能做到哪里

已验证模拟 API、合成素材到 MP4 的工具链；这不等于真实短剧质量验收。影片交付需要技术检查和实际观看、听审。当前支持顺切、逐镜音轨、配乐与字幕，尚不内置口型修正、复杂转场或自动发布。

平台没有开放媒体工具且未配置生成服务时，仍可完成用户选择的剧本或制作包；不会用测试画面冒充成片。

## 继续了解

| 面向使用者 | 面向开发者与 Agent |
| :--- | :--- |
| [平台接入与验证范围](adapters/COMPATIBILITY.md) | [AI 安装入口](INSTALL.md) |
| [模型与密钥设置](short-drama-studio/references/models.md) | [Skill 入口](short-drama-studio/SKILL.md) · [工具参数](short-drama-studio/references/tools.md) |
| [原创剧本示例](examples/script.md) | [工具链检查](verification/check.py) · [适配检查](verification/adapters_check.py) |

---

<p align="center"><strong>让创作按你的节奏推进。</strong><br>Short Drama Studio · <a href="LICENSE">MIT License</a></p>

原创代码与制作方法采用 MIT 许可。作品素材、模型输出和第三方服务的使用条件由使用者确认。图标由项目维护者提供。
