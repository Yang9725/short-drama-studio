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

Download and inspect `bootstrap.py` from:

```text
https://raw.githubusercontent.com/Yang9725/short-drama-studio/main/bootstrap.py
```

Save it to an actual temporary path, then run with an available Python 3.9+ interpreter:

```sh
python3 /actual/temp/path/bootstrap.py --platform workbuddy --open-setup
```

Replace the path and `workbuddy` with the actual values. The bootstrap resolves `main` to an immutable commit before downloading. Use `--ref v0.3.0` only when the user explicitly wants that release; the current main branch carries documentation updates.

Alternatively, clone the repository and run:

```sh
git clone https://github.com/Yang9725/short-drama-studio.git
cd short-drama-studio
python3 install.py --platform workbuddy --open-setup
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

## 4. Let the user configure models

Show the URL returned by the installer or `studio_setup`. The user enters their own service URL, API key and model directly in that local page. Never ask them to paste keys into chat. Role models may inherit a default or be assigned individually; role switches and media-service switches are independent. Saving settings does not call paid models or authorize production.

Do not create eight persistent agents. Wait for a production brief; honor the user's chosen stopping point, including script-only or pre-video production packages.

## Completion response

In the user's language, briefly state the installed platform, verified connection state, any remaining import/restart step and the local model-settings entry. If client validation was unavailable, say so. Do not call paid models to test installation, or announce the whole workflow as complete when client setup remains pending.
