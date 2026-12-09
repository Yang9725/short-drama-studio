<p align="center">
  <img src="assets/logo.png" width="128" height="128" alt="Short Drama Studio logo">
</p>
<h1 align="center">Short Drama Studio</h1>
<p align="center"><strong>Your short-drama studio. From one idea to the deliverable you choose.</strong></p>
<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.en.md">English</a>
</p>
<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-9b8afb" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.9%2B-39c5cf" alt="Python 3.9 or newer">
  <img src="https://img.shields.io/badge/Skill_%2B_MCP-local-e18bd5" alt="Skill and local MCP">
  <a href="https://github.com/Yang9725/short-drama-studio/actions/workflows/check.yml"><img src="https://github.com/Yang9725/short-drama-studio/actions/workflows/check.yml/badge.svg" alt="Offline verification"></a>
</p>
<p align="center"><a href="#start-in-a-minute">Get started</a> · <a href="#choose-your-workflow">Workflows</a> · <a href="#platforms">Platforms</a> · <a href="INSTALL.md">Agent installation guide</a></p>

---

Bring writing, directing, art, storyboarding, sound, editing and review into the AI tools you already use.

**Deliver a script, prepare a package for a video platform, or continue through media generation and editing.** Enable the roles you need, choose your models, and keep project progress locally.

## Start in a minute

### ① Send this to your AI agent

Copy the whole prompt into an agent with local command execution:

```text
Read https://github.com/Yang9725/short-drama-studio/blob/main/INSTALL.md and install the Short Drama Studio Skill and MCP for the platform you are running in. Use the current platform model by default; I will configure custom models only when needed. Verify installation and loading; clearly report any required import steps or unsupported entry point.
```

The host needs GitHub access, local command execution and permission to write configuration. Some clients require confirmation, import or restart. An ordinary web chat cannot automatically install local tools. See [platforms](#platforms).

### ② Start with your current platform model

After installation and loading, the current conversation model can write scripts, define characters and prepare storyboards and prompts. No extra text-model setup is needed. Roles work by stage without starting eight separate agents.

To customize models or role switches, ask your agent to “open Short Drama Studio model settings.” Choose a default custom service or mix platform and custom models by role. Existing custom configurations are preserved.

Default installation does not need a browser. Settings open only when requested, and repeated requests reuse the link without opening more windows. If you close the page, ask to “reopen Short Drama Studio model settings.”

The installer agent explains which roles use the current conversation model, which use custom models or are disabled, and whether image, video and speech generation is available. Ask “show Short Drama Studio model settings and assignments” whenever you need a reminder.

<details>
<summary><strong>Want your own model? Follow these three steps</strong></summary>

1. Ask your agent to “open Short Drama Studio model settings” and open the local page it provides.
2. Click “添加文字服务” (add text service). Enter the service URL, model name and API key from your provider's console. Enter the key only on this page.
3. For all roles, select “自定义 API 模型” (custom API model) as the default and choose the service. For one role, select “自定义 API” and its service on that role. Click “保存设置” (save settings).

To restore platform use, select “当前平台模型” (current platform model) and save. Role switches and image/video/speech services are separate. Ask the agent about unfamiliar fields; never paste keys into chat. The settings page currently uses Simplified Chinese; labels above match the page.

</details>

**Platform billing and quotas still apply. Saving settings does not call models.** Keys stay in a local file or an environment variable you choose, and are not uploaded to GitHub. During model calls, they authenticate to your chosen provider. Do not send keys in chat.

### ③ Describe what you want to make

```text
Create a 30-second vertical, heartwarming short drama with two adult characters and one location.
Stop before video generation. Deliver the script, character definitions, shot-by-shot script,
video prompts and reference-image requirements. I will generate the video on an external platform.
```

## Choose your workflow

| Your goal | Enable | Deliverables |
| :--- | :--- | :--- |
| **Write a story** | Writer, plus producer or review roles as needed | Script, dialogue and pacing |
| **Create on a video platform** | Writer, director, art and storyboard roles as needed | Character and location definitions, shot scripts, prompts and reference requirements |
| **Finish a film in the studio** | Required roles and your media services, or imported assets | Media, sound, subtitles and an edited export |

You do not need every role. Use image generation if you have an image service; generate video externally and import it if you do not have a video API.

```mermaid
flowchart LR
    A[Brief] --> B[Script and characters]
    B --> C[Shots and prompts]
    C --> D[Production package]
    C --> E[Generate or import media]
    E --> F[Sound · subtitles · editing]
    F --> G[Review and film delivery]
```

## Built around your production

| Capability | What it helps with |
| :--- | :--- |
| **Roles on demand** | One coordinator loads the current stage's methods instead of starting eight persistent chats |
| **Your choice of models** | Assign suitable text models to different roles without a bundled provider |
| **Resumable projects** | Keep shot IDs, reference versions, selected assets and progress; revise part of a project |
| **Tools for repetitive work** | Download, inspect, transcode and assemble media with code |
| **Honest usage records** | Track tokens and media costs separately; unavailable usage remains unknown |

Selective reading and file-based handoffs reduce repeated context. **Actual token savings require a comparison at equivalent quality.**

## Platforms

| Integration | Platforms | Current scope |
| :--- | :--- | :--- |
| **Installer adapters** | WorkBuddy, Kimi Code, DeepSeek Harness, Codex, Qwen Code, iFlow, Qoder CLI, CodeBuddy CLI / IDE | Generate or merge configuration; client connection must still be verified |
| **MCP configuration import** | TRAE / TRAE CN, Cherry Studio | Import materials provided; finish setup in the client |
| **Desktop plugin package** | Doubao | CLI connector package generated; not listed in the Doubao store or validated in the client |

Qoder CLI includes international and China editions. These names refer to the relevant agent, CLI or IDE, not every web chat from the same vendor.

New adapters have isolated configuration checks. WorkBuddy's installed-skill listing has been checked. **Real film production has not been accepted on every client.**

[Full platform parameters, paths and verification status →](adapters/COMPATIBILITY.md) (Chinese)

## Your models. Your costs.

- **Text:** The current platform conversation model by default; optional Chat Completions-compatible APIs, selectable by role.
- **Images / speech:** Use tools actually exposed to the current conversation, or configure Images Generations / Audio Speech-compatible services or the asynchronous gateway.
- **Video:** Volcengine Ark video task API, or this project's asynchronous gateway; externally generated media can also be imported.
- **Paid generation:** Requires valid user authorization and a budget. Configuring a model does not start generation.

Compatibility depends on the provider and model. Budget reservations for synchronous image, speech and Ark video calls cannot enforce a provider-side spending cap. Provider bills determine final charges.

[Model settings and API details →](short-drama-studio/references/models.md) (Chinese)

<details>
<summary><strong>Manual installation and requirements</strong></summary>

```sh
git clone https://github.com/Yang9725/short-drama-studio.git
cd short-drama-studio
python3 install.py --platform workbuddy
```

Replace `workbuddy` with your [platform parameter](adapters/COMPATIBILITY.md). Requires Python 3.9+. Media assembly also requires FFmpeg / FFprobe. A build with libass can burn subtitles; otherwise export includes a sidecar SRT.

GitHub distributes source. Local MCP and media processing run on the user's computer; local mode needs no public server. Model requests go to the services the user configures.

The installer backs up configuration, preserves other entries and stops before overwriting locally modified skills. If a DeepSeek profile is missing, only CLI and integration materials are prepared. MCP-only clients can read production methods through `studio_guide`.

Settings: `~/.short-drama-studio/config.json`. Keys: local `secrets.json` (0600 permissions) or environment variables. Ask your agent to “open Short Drama Studio model settings” to configure again.

</details>

## Current limits

The toolchain has been checked using simulated APIs and synthetic media through MP4 export. This is not real short-drama quality acceptance. Film delivery requires technical checks and actual viewing and listening. Current editing supports straight cuts, per-shot audio, music and subtitles; lip-sync correction, complex transitions and automatic publishing are not built in.

Without generation services, the studio can deliver the script or production package you chose. Test footage is never presented as a finished drama.

## Explore

| For creators | For developers and agents |
| :--- | :--- |
| [Platform compatibility](adapters/COMPATIBILITY.md) | [Agent installation entry](INSTALL.md) |
| [Models and credentials](short-drama-studio/references/models.md) | [Skill entry](short-drama-studio/SKILL.md) · [Tool parameters](short-drama-studio/references/tools.md) |
| [Original script example](examples/script.md) | [Toolchain checks](verification/check.py) · [Adapter checks](verification/adapters_check.py) |

Detailed production references and the settings interface are currently in Simplified Chinese. This README is translated; it does not imply that every bundled resource is localized.

---

<p align="center"><strong>Create at your own pace.</strong><br>Short Drama Studio · <a href="LICENSE">MIT License</a></p>

Original code and production methods use the MIT license. Users must confirm the terms for assets, model outputs and third-party services. The icon was supplied by the project maintainer.
