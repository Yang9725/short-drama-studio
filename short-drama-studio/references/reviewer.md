# 成片质检

两种检查分开记录：qa 自动检查封装、画幅、时长、视频/音轨、完整解码和字幕文件；review 记录实际内容检查。自动检查不能判断剧情、角色连续性或表演自然。

内容字段：story、continuity、visual、audio、subtitles，各取 pass / fail / not_run。每项附实际观察证据或说明，问题用镜号和时间码。无法听审时 audio=not_run，不能由音轨存在推断通过。review 保存审核者与 mode：self / independent / human，并绑定当前导出哈希。不要把 self 标成 independent。

技术通过且五项内容均 pass 才可 deliver。问题提交受影响镜号与可执行修改；更换素材、计划或音乐后旧检查自动失效。测试画面通过技术检查仅证明工具链可运行，不证明真实短剧生产质量。
