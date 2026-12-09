# Short Drama Studio — Agent installation contract

Audience: the AI agent performing installation. Human overview: [简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md).

Install only for the host the user is currently using. Do not change model credentials or enable paid generation. Explain results in the user's language. This is one canonical installation contract for all README languages.

## 1. Identify the entry point

The host must be able to read GitHub, execute local commands and write configuration. An ordinary web chat without these capabilities cannot install local software. A cloud shell is not the user's computer; do not claim a cloud localhost settings page is accessible on their computer.

| Current host | `--platform` |
| :--- | :--- |
| WorkBuddy | `workbuddy` |
| Kimi Code / DeepSeek Harness / Codex | `kimi` / `deepseek` / `codex` |
| Qwen Code / iFlow CLI | `qwen` / `iflow` |
| Qoder CLI international / China | `qoder` / `qoder-cn` |
| CodeBuddy CLI / IDE | `codebuddy` / `codebuddy-ide` |
| TRAE international / China | `trae` / `trae-cn` |
| Cherry Studio / Doubao desktop | `cherry` / `doubao` |
| Other local agent | `generic` — materials only; not automatic host registration |

Do not infer the current host from other installed applications. Consult [compatibility and verification status](adapters/COMPATIBILITY.md) for platform-specific behavior; load the relevant section only.

## 2. Run the installer

Read and download installation documents and source using the host fetch/HTTP tools or commands. Do not launch browser windows to read GitHub, verify installation, or check localhost health. A default installation opens no browser; settings are optional and only opened at the user's request.

Download and inspect `bootstrap.py` from:

```text
https://raw.githubusercontent.com/Yang9725/short-drama-studio/main/bootstrap.py
```

Save it to an actual temporary path, then run with an available Python 3.9+ interpreter:

```sh
python3 /actual/temp/path/bootstrap.py --platform workbuddy
```

Replace the path and `workbuddy` with the actual values. The bootstrap resolves `main` to an immutable commit before downloading. Use `--ref <tag>` only when the user explicitly requests a release. Do not add `--open-setup` by default; use it only when the user asks to open settings.

Alternatively, clone the repository and run:

```sh
git clone https://github.com/Yang9725/short-drama-studio.git
cd short-drama-studio
python3 install.py --platform workbuddy
```

The installer backs up and merges configuration. Preserve other MCP entries and user edits. A conflict or nonstandard JSON requires a targeted host-side merge, not replacement of the whole file. Inspect the error; do not bypass the local skill-edit protection. For missing Python or FFmpeg, check the host's managed runtime first and follow its dependency-installation permissions. FFmpeg is needed for media assembly, not initial script writing.

## 3. Finish the correct integration

| Installation result | Required next action |
| :--- | :--- |
| Configuration merged | Load in a new session or restart as required, then verify tools |
| TRAE / Cherry import materials | Read `mcp_fragment` from the receipt and import through the client's UI; use `--mcp-config <confirmed JSON path>` only when the real path is known |
| Doubao plugin generated | Generated package is at `~/.short-drama-studio/adapters/doubao/plugin/`; complete the official account/client workflow from the compatibility guide. It is not installed or store-listed merely because it was generated |
| DeepSeek profile missing | Report CLI ready and MCP registration pending; default profile is `desktop`, selectable with `install.py --dsh-profile` |
| Generic materials | Connect using the actual host's documented mechanism; do not claim automatic registration |

Report these as separate facts: files installed, host configuration written, client tools loaded. Check `installation.json` and its referenced paths. Where client tools are available, run `tools/list` and a read-only `studio_models` call. MCP-only clients should call `studio_guide` with `stage=overview`, then load only the current production stage. Never treat generated configuration as proof of a live connection.

## 4. Use the current platform model by default

New installations use `default_execution=host`. The current conversation model performs enabled text roles by loading their stage guides; no separate API, provider selection or settings page is required. `configured=false` means no custom API profile, not that host work is blocked. Do not extract/copy host credentials or claim a platform model name or usage that the host has not reported. Platform billing and quotas still apply.

Preserve existing custom routes. For `execution=custom`, use the configured API and its authorization rules; do not silently fall back on configuration errors. For host mode, `studio_role_run` returns an `awaiting_host` task with instructions and input for YOU to complete. It is not a generated result or evidence of a model call. Alternatively follow the guide directly with the current conversation model. Save artifacts using available file tools; when unavailable deliver in chat and report that no project file was saved.

Open `studio_setup` only when the user asks to customize models, change role switches, explicitly open settings, or repair an intended custom route. The user enters service URL, key and model in the local page; never request keys in chat. Default and per-role execution can select host/custom; role and media switches remain independent. Saving settings does not call models or authorize production.

Use platform media tools only if actually exposed to this conversation. Missing image/video/speech capability does not block scripts and production packages. Configure a media service only when needed, or import externally generated assets. Do not create eight persistent agents. Honor the user's chosen stopping point.

## Completion response — required beginner walkthrough

Always send a readable completion message in the user's language, not a dump of JSON, configuration paths or tool names. Use `studio_models` (CLI: `short-drama-studio models`) for current facts; the install receipt also includes a read-only `model_overview` with `user_guidance`. It describes configuration, not client connection or a successful provider call. If reading settings failed, say the model arrangement is unknown and help resolve it; never replace this with an assumed default.

Include these points once after installation; on first use include any missing guidance briefly. Keep unrelated production replies short.

1. **What is ready and what remains:** Name the actual platform. Separate files/configuration written from tools loaded. If import/restart/profile setup remains, state the exact next action first and do not say “ready to create” yet. Do not test paid generation.
2. **Which roles use which model:** Group enabled host roles by name and say “the model in this conversation; no extra key needed.” Show a specific platform model name only when exposed reliably by the host, not inferred from its product name. List custom roles with their actual configured model, distinguishing configured from tested; list disabled roles. Sound/editing/art text planning does not imply audio/video/image generation.
3. **Images, video, speech:** State each service's actual custom-enabled status. Check the tools actually exposed to this conversation without generating media; if none are exposed, say no platform tool is available here, and suggest custom service setup or external generation/import. If not checked, label it unconfirmed. Never infer media tools from a paid platform subscription.
4. **One easy way to start:** Give one copyable brief, e.g. “帮我写一条30秒温情短剧，先交付剧本和分镜，不生成视频”. Adapt to enabled roles and actual connection state. Do not execute this sample without a request.
5. **How to customize:** Give the exact user action “打开短剧工作室模型设置” (or its localized equivalent). When requested, choose ONE route: call `studio_setup`, or run the CLI setup command (or the installer with `--open-setup`), never all of them. These routes request one system browser opening and return `browser_action`. For `open_requested` or `reused`, do not open the URL again with browser tools or OS commands. For `manual_link`, provide the actual clickable link for the user and do not automatically retry. A URL-only call (`not_requested`) may be opened once if explicitly requested. Never invent a settings URL. If the user closed the page and explicitly asks to reopen, use `studio_setup {"reopen":true}` or `short-drama-studio setup --reopen` once. Do not use reopen for installation verification or retries. Explain the page in plain language: add a text service; enter service URL, model name and API key; switch default execution to custom API and select that service; save. To change one role only, select custom API and a service on that role. To restore platform use, select current platform model and save. Role switches and media-service switches are independent. Image/video/speech are configured in their own sections; speech also needs a voice name.
6. **Keys and costs:** Enter keys only on the local page, never in chat. Saving settings makes no model call. Platform use follows platform billing and quotas; custom calls follow the provider's charges. Do not open settings automatically just to display this explanation.

Example style for a fresh install with tools verified (replace every status with observed facts; do not copy as evidence):

> 短剧工作室已安装并加载，可以开始文字创作。
>
> 制片、编剧、导演、美术、分镜、声音方案、剪辑方案和质检文字任务：使用当前对话的模型，无需另填密钥。图片、视频、配音：未启用自定义服务；当前平台可用的生成工具为……（未检查则写待确认）。
>
> 现在可以直接说：「帮我写一条30秒温情短剧，先交付剧本和分镜，不生成视频。」
>
> 想换模型或调整角色，直接说：「打开短剧工作室模型设置。」添加服务，填地址、模型名和密钥，选择默认或对应角色使用自定义服务，再保存。不清楚字段时，让助手解释；密钥不要发到聊天里。以后也能切回当前平台模型。
>
> 保存设置不会调用模型；实际使用按平台或服务商规则计费。
