# 给 AI 平台执行的安装指令

目标：在用户当前平台安装短剧工作室 Skill 和本地 MCP，完成后让用户自行配置模型。安装不需要任何服务商 API Key，不调用收费模型。

1. 根据你实际所在平台选 `workbuddy`、`kimi`（Kimi Code）、`deepseek`（Harness）、`codex`、`qwen`（Qwen Code）、`iflow`、`qoder`（CLI 国际版）、`qoder-cn`（CLI 中国版）、`codebuddy`（CLI）、`codebuddy-ide`、`trae`（国际版）、`trae-cn`（中国版）、`cherry`、`doubao`；其他支持文件与命令行的平台选 `generic`。不要根据电脑上安装了哪些软件猜当前平台。
2. 获取本仓库的 `bootstrap.py`，检查脚本后保存到临时目录。用平台可用的 Python 3.9+ 执行：

```sh
python3 /临时目录/bootstrap.py --platform workbuddy --open-setup
```

将 workbuddy 替换为当前平台。下载地址：`https://raw.githubusercontent.com/Yang9725/short-drama-studio/main/bootstrap.py`。也可用 git clone 本仓库后执行 `python3 install.py --platform <平台> --open-setup`。

3. 脚本会下载固定提交的公开源码、复制完整 Skill、合并 MCP 设置并备份原文件。不得改写其他 MCP、模型或用户角色设置；出现同名冲突或非标准配置时保留现状，读取错误信息后只处理该工作室条目。DeepSeek 默认采用 desktop profile，可通过 install.py 的 --dsh-profile 指定。
4. 读取安装回执，只有确认技能和 MCP 配置存在才报告已安装。平台重启/新会话后可加载；如只有 CLI 可用，如实说明。不同平台版本可能有发现/连接差异；可使用已安装技能中的 CLI 继续，不把配置写入等同于客户端连接成功。
5. 向用户展示安装工具输出的本地设置链接。用户在浏览器直接填写自己的服务地址、API Key 和模型；不要让用户把密钥发到聊天里。八角色支持继承默认模型，也可分别覆盖。
6. 如果 Python 或 FFmpeg 不可用，优先检查平台托管运行时。只有媒体合成需要 FFmpeg；若需安装依赖，按宿主现有权限流程处理，不能假称依赖已存在。不要下载并运行不明来源二进制。
7. 安装完成后无需创建八个常驻 Agent。默认一个调度者按阶段运行，等用户给制作需求后继续。

普通网页聊天若无本地文件/命令/MCP能力，不能靠一句话改变电脑设置；请直接说明该入口不具备安装能力。

## 新平台的安装终点

先读 [平台适配表](adapters/COMPATIBILITY.md)。TRAE/Cherry 默认生成可导入 MCP JSON，需客户端导入；确认实际 JSON 配置路径后可传 `--mcp-config` 合并。豆包生成电脑版 CLI 插件包，不等于已安装、上传或上架，按适配表完成官方流程；普通豆包聊天不能承诺本机安装。不同产品的同名网页/IDE/CLI入口不得混淆。

MCP 客户端加载后调用 `studio_guide` 的 overview 获取制作方法，然后只加载当前阶段；这是没有原生 Skill 的客户端入口。先做 tools/list 和 studio_models 等只读调用，成功才报告 MCP 已连接。用户仍自行配置模型和角色开关。
