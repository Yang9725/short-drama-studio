# 使用者自行配置模型

本套件不预设供应商、商业模型名或密钥。宿主负责对话与工具调度；`role_run` 则读取本机配置，真实调用使用者为角色指定的文字模型。仅切换角色方法不构成模型切换。

## 设置入口

MCP：`studio_setup {}` 返回本机设置 URL。CLI：`python3 scripts/setup_ui.py --open`。配置页只绑定 127.0.0.1，用户直接填写密钥，模型密钥不进入聊天。`studio_models {}` 查看不含密钥的路由。

一个文字服务包含 base_url、model、可选 api_key_env；base_url 填服务商要求的接口根地址，工具在其后追加 `/chat/completions`。用户在网页输入的密钥存入本机 secrets.json；环境变量优先。默认服务可被八角色继承；角色可覆盖服务及模型名。模型名称须填写实际已开通的 ID，不根据宣传名称猜测。

## 角色调用

`studio_role_run` 参数：path、role、prompt、approval，选填 files（项目内相对文字文件路径）、max_tokens。role 取 producer/writer/director/artist/storyboard/sound/editor/reviewer。approval 记录用户当前有效的调用授权，不能伪造。输出保存到项目 jobs/，采用后才写入 script.md/plan.json。只读取当前角色方法和指定资料，输入上限48000字符，输出默认3000 tokens。

该接口当前为文字调用，不自动解析图片/音轨/视频。导演与质检需要实际感知时应调用宿主提供的感知工具或交人工；不凭文字API自称已看过/听过。用户未允许额外收费调用时，可使用宿主当前模型进行文字策划，不调用 role_run。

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
