# -*- coding: utf-8 -*-
"""Generate a Doubao desktop CLI connector package, without account upload."""
import json
from pathlib import Path
import shutil


def build_plugin(base,target):
    base,target=Path(base),Path(target)
    target.mkdir(parents=True,exist_ok=True)
    def put(rel,obj):
        p=target/rel;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    put("plugin.json",{"name":"short-drama-studio","version":"0.4.2","description":"按需开启角色的短剧制作工作室，默认使用当前平台模型，自定义模型可选。",
        "extensions":{"com.doubao":{"displayName":{"zh":"短剧工作室"},"pluginVisiblePlatforms":["pc"]}}})
    put("com.doubao/cli.json",{"connectors":{"short-drama-studio":{
        "install":{"default":["npm install -g git+https://github.com/Yang9725/short-drama-studio.git#v0.4.2"]},
        "versionCheck":{"default":["short-drama-studio version"]}}}})
    skills=target/"skills/short-drama-studio"
    # Files are copied into a generated, dedicated output directory only.
    if skills.exists():shutil.rmtree(skills)
    shutil.copytree(base/"short-drama-studio",skills,ignore=shutil.ignore_patterns("__pycache__","*.pyc",".studio-install.json"))
    p=skills/"SKILL.md";s=p.read_text(encoding="utf-8")
    s=s.replace('---\n\n# 短剧制作工作室','metadata:\n  display_name: 短剧工作室\n  display_description: 从需求到剧本、分镜、外部平台制作包或影片，角色和模型按需配置。\n---\n\n# 短剧制作工作室',1)
    s+='''\n## 豆包电脑版 CLI 模式\n\n此包使用 CLI 连接器，不提供远程 MCP。先检查 `short-drama-studio version`，未安装时使用连接器安装；Python 3.9+ 必需，合成另需 FFmpeg。运行 `short-drama-studio models` 查看开关与模型，按其中 user_guidance 向用户说明当前安排、媒体能力、开始示例及自定义设置步骤，不能把插件生成当作客户端加载成功；默认由当前会话模型按方法完成文字工作，无需额外密钥；仅用户需要自定义模型、调整开关或修复自定义路由时运行 `short-drama-studio setup`，由用户在本机页面填写。setup 已处理浏览器打开，返回 open_requested/reused 时不要另开链接；失败仅给可点击链接，用户明确要求重新打开时才用 setup --reopen。若运行在云沙箱，不能声称 localhost 页面可由用户电脑访问，应说明需要电脑版本地执行。

`short-drama-studio guide overview` 读取工作室方法，`short-drama-studio guide tools` 查看参数；`short-drama-studio <operation> --project <绝对路径> --args <JSON>` 执行制作操作。`studio_models`/`studio_setup` 分别映射 models/setup，其他 studio_ 前缀移除后使用 CLI 操作。参数不足时采用用户授权的暂定值或补齐必要输入；host 返回 awaiting_host 时由当前会话实际完成任务；仅 custom 缺失模型/密钥时引导设置，执行失败读取错误并停止相关步骤，不编造成功。关闭角色不得调用。\n'''
    p.write_text(s,encoding="utf-8")
    return target


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);ns=p.parse_args()
    print(build_plugin(Path(__file__).resolve().parents[1],ns.output))
