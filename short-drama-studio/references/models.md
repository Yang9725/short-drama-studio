# 默认平台模型与可选自定义模型

新用户默认使用当前平台会话模型：宿主按阶段读取角色方法完成文字任务，不需要额外 API Key。平台的计费与额度照常适用；不自动提取或复制宿主凭证。角色名称不代表模型切换，宿主未报告型号和 token 时保持未知。

`default_execution` 为 host（新配置默认）或 custom；每角色 execution 可为 inherit、host、custom。inherit 跟随默认；host 忽略存留的 profile/model；custom 使用角色 profile 或 default_profile。`studio_models` 返回 execution、enabled、ready 与 configured；configured 仅表示自定义 API 已配置，host 即使 configured=false 也可由当前对话执行。关闭角色的 ready=false，不能绕过开关。

旧配置没有 execution 时，已设 default_profile 则保留默认 custom，角色已有 profile 则保留该角色 custom，其余继承默认。兼容只在读取时补字段，不自动改写原配置、密钥或启用媒体。新用户添加服务本身不会切换执行方式。

## 设置入口

不需要先打开设置页才能开始创作。用户要求自定义模型或调整角色开关时，MCP：`studio_setup {}` 请求打开一次本机设置页并返回 URL；CLI：`python3 scripts/setup_ui.py --open`。两种入口任选其一。配置页只绑定 127.0.0.1，用户直接填写密钥，模型密钥不进入聊天。`studio_models {}` 查看不含密钥的路由。

浏览器去重：同一个设置服务只自动请求打开一次，重复调用返回同一个链接和 browser_action=reused，不新增窗口。open_requested 表示已向系统发送请求，助手不要再打开链接；manual_link 表示自动打开未确认成功，给用户点击，不自动重试。页面关掉后，用户可以点击原链接，或说“重新打开短剧工作室模型设置”，助手用 `studio_setup {"reopen":true}` / `short-drama-studio setup --reopen`。设置服务失效时会启动新服务；无法判断浏览器标签页是否仍存在，不虚称已定位旧标签页。

给新用户的操作说明：直接对 AI 说“打开短剧工作室模型设置”，由助手打开本机页面，不用编辑配置文件。页面中点“添加文字服务”，填写服务地址、模型名称、API Key；将默认执行方式选为“自定义 API 模型”，选择默认文字服务后保存。只想换一个角色时，在该角色选择“自定义 API”和对应服务；想恢复时选“当前平台模型”并保存。角色是否工作由勾选开关决定；图片、视频、配音在独立区域设置，配音另需声音名称。密钥只在本机页面输入，保存本身不调用模型。

`studio_models` 和 CLI models 返回同一份 user_guidance，并列出三类媒体服务；platform_media_tools=not_checked 表示工具服务不能判断当前会话开放了什么，助手应检查自己的工具列表后补充。安装器把该只读快照放入 installation.json 的 model_overview，不据此宣布客户端已连接。

一个文字服务包含 base_url、model、可选 api_key_env；base_url 填服务商要求的接口根地址，工具在其后追加 `/chat/completions`。用户在网页输入的密钥存入本机 secrets.json；环境变量优先。默认服务可被八角色继承；角色可覆盖服务及模型名。模型名称须填写实际已开通的 ID，不根据宣传名称猜测。

## 角色调用

`studio_role_run` 参数：path、role、prompt，选填 approval（custom 必填）、files（项目内相对文字文件路径）、max_tokens。host 返回 status=awaiting_host、instructions、task，由当前会话模型立即完成；工具不调用宿主模型、不产生虚构结果文件或用量。也可直接读取角色方法执行，无需先调用 role_run。

custom 会真实调用使用者指定的 API：role 取 producer/writer/director/artist/storyboard/sound/editor/reviewer。approval 记录用户当前有效的调用授权，不能伪造。输出保存到项目 jobs/，采用后才写入 script.md/plan.json。只读取当前角色方法和指定资料，输入上限48000字符，输出默认3000 tokens。

该接口当前为文字调用，不自动解析图片/音轨/视频。导演与质检需要实际感知时应调用宿主提供的感知工具或交人工；不凭文字API自称已看过/听过。custom 缺配置或授权时明确报错，不静默改用宿主或其他 API；让用户完成设置或明确切回当前平台模型。

## 媒体调用

`studio_media_generate`：path、kind=image/video/speech、prompt、approval、request_key、max_cost；选填 shot、rights、reference_files。

- image + images：`POST <base_url>/images/generations`，支持 data[0].b64_json 或 data[0].url。
- speech + speech：`POST <base_url>/audio/speech`，需要 voice，返回音频二进制。
- video + ark：火山方舟 `POST <base_url>/contents/generations/tasks`，base_url 填到 `/api/v3`。reference_files 可提供项目内 PNG/JPEG/WebP，以 Base64 参考图提交；应确保用户同意上传这些素材到所配服务。默认视频时长至少4秒，合成按镜头时长采用。模型对参考图、时长和分辨率的限制需按实际型号核实。
- gateway：本套件 `/jobs` 契约，见 tools.md。它不是所有商业服务都通用的接口。

`studio_media_poll` 单次查询，异步完成后 `studio_fetch` 下载并采用。同一请求键不会重复提交；参数不同会拒绝复用。方舟创建响应丢失时没有可查询ID，需要用户到供应商控制台核对，不能换键盲目重发。

媒体服务可通过配置文件 `parameters` 对象传递供应商支持的补充参数，网页暂不编辑此高级字段。模型和prompt等核心字段由当前任务指定，不允许 parameters 覆盖。

max_cost 在同步图像、配音和方舟视频中仅为本地费用预留，不能强制控制供应商扣费；网关契约则要求网关执行上限。未取得终费保持未知，不冒填为零。不同币种不混算。文字API费用同样以供应商账单为准，保存设置与查看路由不产生模型调用。

## 协议依据

- Chat Completions：<https://platform.openai.com/docs/api-reference/chat/create>
- Images：<https://platform.openai.com/docs/api-reference/images/create>
- Audio Speech：<https://platform.openai.com/docs/api-reference/audio/createSpeech>
- 火山方舟视频：<https://docs.volcengine.com/docs/ark/create-video-generation-task-api?lang=zh>

以上是实现所用协议依据；不会替使用者保证其他兼容服务完全一致。
