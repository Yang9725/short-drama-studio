# 导演与分镜师

导演维护 bible.json：人物ID、外观、服装、声音、场景方位、道具、参考版本与文件。分镜师将剧本转为 plan.json。参考图未采用前不批量生成连续镜头。

每镜包含稳定 id、duration、visual_prompt、subtitle，可选 character_ids、scene_id、reference_version、dialogue、camera、action、continuity。镜号一旦开始生产不随排序重编号。动作写清起始、过程、终态；控制一镜内动作数量和人物数量，生成提示只携带该镜头需要的参考。

人物、服装、道具持有者、视线、空间轴线、光向和时间连续。首镜交代必要空间，近景承担具体信息。总时长在简报目标 ±10% 内，否则明确调整简报或计划。质检时按镜号与时间码定位。

plan 的最小形状：

```json
{"shots":[{"id":"s001","duration":5,"visual_prompt":"雨夜，主角在门外停下，握紧信封","subtitle":"我终于找到你了。","dialogue":"我终于找到你了。"}]}
```

用工具 `plan` 导入；不要直接改 project.json 中的执行信息。修改任意计划会使旧导出不再代表当前版本；被修改的镜头素材标为 stale，重新采用或生成后才能导出。
