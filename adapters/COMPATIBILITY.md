# 平台接入与验证范围

2026-12-09，v0.4.2。配置生成测试不代表客户端已连接；新平台均待客户端实际制作验收。

| 平台参数 | 接入方式 | 当前验证 |
|---|---|---|
| workbuddy | Skill + 合并 ~/.workbuddy/.mcp.json | 隔离安装、原生技能列表识别；完整付费制作未测 |
| kimi | Kimi Code Skill + ~/.kimi-code/mcp.json | 隔离配置检查；不指普通 Kimi 网页聊天 |
| deepseek | Harness 本地 bundle | 隔离配置检查；缺 profile 时仅生成材料 |
| codex | Skill + config.toml | 隔离配置检查 |
| qwen | Qwen Code ~/.qwen/skills + settings.json | 隔离安装、合并与升级检查 |
| iflow | iFlow CLI ~/.iflow/skills + settings.json | 隔离安装、合并与升级检查 |
| qoder | Qoder CLI ~/.qoder/skills + ~/.qoder/settings.json | 隔离安装、合并与升级检查；不覆盖 IDE 配置 |
| codebuddy | CodeBuddy CLI ~/.codebuddy/skills + 按优先级选择 MCP 文件 | 隔离安装、合并与升级检查 |
| codebuddy-ide | CodeBuddy IDE ~/.codebuddy/skills + ~/.codebuddy/mcp.json | 隔离安装、合并与升级检查 |
| trae | 生成 MCP 导入 JSON；Skill 放 ~/.trae/skills | 生成检查；在客户端导入并确认技能路径，不猜版本相关配置位置 |
| trae-cn | 中国版 ~/.trae-cn/skills + MCP 导入 | 生成检查；按客户端导入 |
| qoder-cn | 中国版 ~/.qoder-cn/settings.json + Skill | 隔离配置检查 |
| cherry | 生成 MCP 导入 JSON | 生成检查；设置→MCP 导入。Skill 文件仅存储供参考，主要用 studio_guide 读取方法 |
| doubao | 生成豆包电脑版插件 + CLI 连接器 | 结构与命令检查；未上传豆包商店，未验证客户端安装 |
| generic | 通用 Skill + MCP JSON | 文件生成检查 |

## 一句话安装的适用条件

宿主能读取 GitHub、执行 Python 3.9+、写用户配置。按 INSTALL.md 选具体入口；有权限弹窗按客户端规则确认。TRAE/Cherry 导入和豆包插件安装可能需要用户操作，不能报告自动安装已完成。重启或新会话后以客户端工具列表及一次只读调用确认连接。

新用户默认由当前平台会话模型按角色方法完成文字工作，包括 DeepSeek Harness；不复制平台密钥，也不要求再次配置文字 API。需要先在宿主内具备可用的对话模型。平台的媒体工具只有实际开放给当前会话时才能调用；自定义 API 是可选项。已有自定义路由保留。此模式已做离线任务交接检查，尚未逐个平台完成真实会话验收。

默认安装和验证不打开浏览器；模型设置由用户要求时再打开，同一设置服务重复调用会复用链接、不重复弹窗。明确要求重新打开时才使用 reopen。此修复验证了本地 MCP/CLI 并发调用，未据此声称 Harness 自身的登录、授权浏览器窗口也能受本项目控制。

只有 MCP 的客户端先调用 `studio_guide(stage="overview")`，再按当前阶段读取 writer/director/art/sound/editor/reviewer/tools 等，不必另开八个 Agent。

## TRAE / Cherry

运行 `install.py --platform trae` 或 `--platform cherry`，回执提供 mcp_fragment。客户端支持 JSON 导入时导入它；已确认配置文件位置的 Agent 可用 `--mcp-config <实际JSON路径>` 合并，非标准 JSON 不会改写。不得因为文件写好就宣布已连接。

## 豆包电脑版

仓库提供 [可下载插件包](doubao-plugin.zip)，使用官方打包器生成。导入/上传按客户端及账号权限处理。

运行 `python3 install.py --platform doubao`，在 `~/.short-drama-studio/adapters/doubao/plugin/` 生成插件。它使用 CLI 连接器，不提供远程 MCP；目前没有豆包商店安装链接。已使用官方 `@doubao-dev/cli@1.0.1` 的 PluginProject 离线读取与打包校验（1 个 Skill）。通过本人账号上传或导入；登录、发布及上架声明按豆包流程完成。GitHub 发布不等于豆包商店上架。

连接器安装命令来自 GitHub v0.4.2：`npm install -g git+https://github.com/Yang9725/short-drama-studio.git#v0.4.2`，需 Node、Git、Python；Linux 连接器只支持 npm 安装，因此增加统一 Node CLI 桥。默认使用豆包当前会话模型完成文字角色；需要自定义时再运行 `short-drama-studio setup`。云沙箱不能访问用户电脑 localhost，不能套用本机设置页方案；应使用电脑版本地执行入口。未向 npm registry 发布同名包。

## 官方依据（接口与路径，需按客户端版本核对）

- Qwen Code: https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/ ; https://qwenlm.github.io/qwen-code-docs/en/users/features/mcp/
- Qoder CLI: https://docs.qoder.com/cli/Skills ; https://docs.qoder.com/cli/mcp-reference ; https://docs.qoder.cn/cli/mcp-reference
- CodeBuddy: https://www.codebuddy.ai/docs/cli/mcp ; https://www.codebuddy.cn/docs/ide/User-guide/MCP ; https://www.codebuddy.ai/docs/ide/Features/Skills
- iFlow: https://platform.iflow.cn/cli/examples/skill ; https://platform.iflow.cn/cli/configuration/settings ; https://platform.iflow.cn/cli/configuration/iflow
- TRAE: https://docs.trae.cn/ide/model-context-protocol ; https://docs.trae.cn/ide_skills
- Cherry Studio: https://docs.cherry-ai.com/advanced-basic/mcp/config
- 豆包: https://open.doubao.com/document/plugin-docs-center/build/prepare-dev-env-dbx-cli ; 官方 @doubao-dev/cli 1.0.1 随包 references/protocols/doubao/package/{plugin-json,cli-connectors,business-skills}.md。

CodeBuddy CLI 按官方优先级选择已存在的 ~/.codebuddy/.mcp.json、~/.codebuddy/mcp.json、~/.codebuddy.json；都不存在时创建第一项。JSONC 遇注释时保留原文件并要求宿主合并，不用覆盖方式抹掉注释。iFlow 原生 Skill 市场格式与通用 SKILL.md 存在差异，本版本以 MCP studio_guide 作为可靠方法入口，Skill 目录仅保留材料待客户端验证。
