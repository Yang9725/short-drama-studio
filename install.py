#!/usr/bin/env python3
"""Install the skill and local MCP. Existing settings are merged and backed up."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent
NAME = "short-drama-studio"
VERSION = "0.4.2"
ADAPTERS = json.loads((BASE/"adapters/platforms.json").read_text(encoding="utf-8"))
PLATFORMS = ("workbuddy", "kimi", "deepseek", "codex", "generic", *ADAPTERS)


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(value, ensure_ascii=False, indent=2)+"\n" if not isinstance(value, str) else value
    fd, temp = tempfile.mkstemp(dir=str(path.parent), prefix=".studio-install-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
        os.chmod(temp, 0o600); os.replace(temp, path)
    finally:
        if os.path.exists(temp): os.unlink(temp)


def backup(path):
    if path.exists():
        shutil.copy2(path, path.with_name(path.name+".studio-backup-"+datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")))


def merge_json(path, server):
    if path.exists():
        try: data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            raise ValueError("现有配置不是标准 JSON，未修改；请由宿主合并生成的配置片段: "+str(path))
    else: data = {}
    servers = data.setdefault("mcpServers", {})
    current = servers.get(NAME)
    if current == server: return "already_configured"
    if current and "short-drama-studio" not in json.dumps(current):
        raise ValueError("已有同名 MCP 指向其他服务，未覆盖")
    servers[NAME] = server
    backup(path); put(path, data)
    return "configured"


def merge_codex(path, server):
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    block = '[mcp_servers.short-drama-studio]\ncommand = %s\nargs = [%s]\n\n[mcp_servers.short-drama-studio.env]\nSTUDIO_PROJECTS_ROOT = %s\nSHORT_DRAMA_HOME = %s\n' % (
        json.dumps(server["command"]), json.dumps(server["args"][0],ensure_ascii=False),
        json.dumps(server["env"]["STUDIO_PROJECTS_ROOT"],ensure_ascii=False),json.dumps(server["env"]["SHORT_DRAMA_HOME"],ensure_ascii=False))
    start,end = "# BEGIN short-drama-studio","# END short-drama-studio"
    if start in text and end in text:
        text = re.sub(re.escape(start)+r".*?"+re.escape(end)+r"\n?", "", text, flags=re.S)
    elif re.search(r"\[mcp_servers[.\"'].*short-drama-studio", text):
        raise ValueError("已有非本安装器管理的同名 MCP，未覆盖")
    backup(path); put(path,text.rstrip()+"\n\n"+start+"\n"+block+end+"\n")
    return "configured"


def copy_skill(source, target):
    if source.resolve() == target.resolve(): return
    marker = target/".studio-install.json"
    if target.exists():
        if not marker.exists():
            raise ValueError("同名技能存在且非本安装器管理，未覆盖: "+str(target))
        installed=json.loads(marker.read_text())
        for name,expected in installed.get("files",{}).items():
            p=target/name
            if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=expected:
                raise ValueError("已有技能被本地修改，请备份后移走再更新: "+str(p))
        shutil.move(str(target),str(target.with_name(target.name+".backup-"+datetime.datetime.now().strftime("%Y%m%d%H%M%S%f"))))
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copytree(source,target,ignore=shutil.ignore_patterns("__pycache__","*.pyc",".studio-install.json"))
    files={str(p.relative_to(target)):hashlib.sha256(p.read_bytes()).hexdigest() for p in target.rglob("*") if p.is_file()}
    put(marker,{"version":VERSION,"files":files})


def model_overview(state_home):
    # Use the same read-only summary as MCP/CLI, with the target user's settings.
    # Never inherit a different user's SHORT_DRAMA_HOME or echo configuration errors.
    try:
        result=subprocess.run([sys.executable,str(BASE/"adapters/cli.py"),"models"],
            env=dict(os.environ,SHORT_DRAMA_HOME=str(state_home)),capture_output=True,text=True,timeout=10,check=True)
        return json.loads(result.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return {"error":"无法读取已有模型设置，请让助手检查本机配置；尚未确认各角色使用哪个模型。"}


def install(platform,destination=None,projects_root=None,user_home=None,configure_mcp=True,dsh_profile="desktop",mcp_config=None):
    user=Path(user_home or Path.home()).expanduser().resolve()
    state_home=user/".short-drama-studio"
    state_home.mkdir(parents=True,exist_ok=True);os.chmod(state_home,0o700)
    roots={"codex":Path(str(user/".codex") if user_home else os.environ.get("CODEX_HOME",str(user/".codex"))),
           "kimi":Path(str(user/".kimi-code") if user_home else os.environ.get("KIMI_CODE_HOME",str(user/".kimi-code"))),
           "deepseek":Path(str(user/".dsh") if user_home else os.environ.get("DSH_HOME",str(user/".dsh"))),
           "workbuddy":user/".workbuddy","generic":user/".agents"}
    if platform in ADAPTERS:
        roots[platform]=user/ADAPTERS[platform]["root"]
    platform_root=roots[platform].expanduser().resolve()
    target=(Path(destination).expanduser().resolve() if destination else user/ADAPTERS[platform]["skill"] if platform in ADAPTERS else platform_root/"skills")/NAME
    copy_skill(BASE/NAME,target)
    root=Path(projects_root).expanduser().resolve() if projects_root else user/"short-drama-projects"
    root.mkdir(parents=True,exist_ok=True)
    server={"command":sys.executable,"args":[str(target/"scripts/mcp_server.py")],
            "env":{"STUDIO_PROJECTS_ROOT":str(root),"SHORT_DRAMA_HOME":str(state_home)}}
    fragment=state_home/"adapters"/platform/"mcp.json";put(fragment,{"mcpServers":{NAME:server}})
    state="cli_ready";config_path=None
    if configure_mcp:
        if platform in ADAPTERS:
            adapter=ADAPTERS[platform]
            if mcp_config or adapter["mode"]=="merge":
                config_rel=next((x for x in adapter.get("config_candidates",[]) if (user/x).is_file()),adapter.get("config"))
                config_path=Path(mcp_config).expanduser().resolve() if mcp_config else user/config_rel
                state=merge_json(config_path,server)
            else:
                state="cli_ready_plugin_generated" if adapter["mode"]=="plugin" else "cli_ready_mcp_import_required"
        elif platform in ("kimi","workbuddy"):
            config_path=platform_root/("mcp.json" if platform=="kimi" else ".mcp.json")
            state=merge_json(config_path,server)
        elif platform=="codex":
            config_path=platform_root/"config.toml";state=merge_codex(config_path,server)
        elif platform=="deepseek":
            bundle=state_home/"adapters/deepseek/bundle"
            put(bundle/"package.json",{"name":"dsh-short-drama-studio","version":VERSION,"private":True,
                "dsh":{"bundle":{"patch":"./cordis.patch.yml"}}})
            put(bundle/"cordis.patch.yml",[{"insert":[{"id":NAME,"name":"@deepseek-ai/dsh-mcp-client",
                "config":dict(serverName=NAME,transport="stdio",toolLoading="on-demand",**server)}]}])
            profile=platform_root/"profiles"/dsh_profile/"package.json"
            if profile.is_file():
                data=json.loads(profile.read_text(encoding="utf-8"))
                bundles=data.get("dsh",{}).get("profile",{}).get("bundles")
                if not isinstance(bundles,list):
                    raise ValueError("DSH profile 格式不识别，技能已复制但 MCP 未注册")
                data.setdefault("dependencies",{})["dsh-short-drama-studio"]="link:"+str(bundle)
                if "dsh-short-drama-studio" not in bundles:bundles.append("dsh-short-drama-studio")
                modules=profile.parent/"node_modules";modules.mkdir(exist_ok=True)
                link=modules/"dsh-short-drama-studio"
                if (link.exists() or link.is_symlink()) and (not link.is_symlink() or link.resolve()!=bundle.resolve()):
                    raise ValueError("DSH 已有同名插件，未覆盖")
                if not link.exists():link.symlink_to(bundle,target_is_directory=True)
                backup(profile);put(profile,data);config_path=profile;state="configured"
            else:state="cli_ready_mcp_profile_missing"
        else:state="cli_ready_mcp_fragment_generated"
    if platform=="doubao":
        from adapters.doubao import build_plugin
        build_plugin(BASE,state_home/"adapters/doubao/plugin")
    setup={"command":sys.executable,"args":[str(target/"scripts/setup_ui.py"),"--open"],"env":{"SHORT_DRAMA_HOME":str(state_home)}}
    receipt={"version":VERSION,"platform":platform,"skill":str(target),"configuration":str(config_path) if config_path else None,
        "mcp_state":state,"mcp_fragment":str(fragment),"projects_root":str(root),"model_configuration":str(state_home/"config.json"),
        "setup":setup,"models_configured":(state_home/"config.json").exists(),
        "model_overview":model_overview(state_home),
        "media_tools":{"ffmpeg":bool(shutil.which("ffmpeg")),"ffprobe":bool(shutil.which("ffprobe"))},
        "note":"安装不会调用收费模型。新会话/重启宿主后加载；新用户默认使用当前平台模型完成文字工作，无需额外密钥。已有自定义路由保留；需要自定义模型时再打开设置页。"}
    put(state_home/"installation.json",receipt);return receipt


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--platform",required=True,choices=PLATFORMS)
    p.add_argument("--mcp-config",help="用户或宿主确认的 MCP JSON 配置路径；用于 TRAE 等版本相关位置")
    p.add_argument("--destination");p.add_argument("--projects-root");p.add_argument("--user-home")
    p.add_argument("--skip-mcp",action="store_true");p.add_argument("--dsh-profile",default="desktop")
    p.add_argument("--open-setup",action="store_true");ns=p.parse_args()
    try:
        r=install(ns.platform,ns.destination,ns.projects_root,ns.user_home,not ns.skip_mcp,ns.dsh_profile,ns.mcp_config)
        print(json.dumps(r,ensure_ascii=False,indent=2))
        if ns.open_setup:subprocess.run([r["setup"]["command"]]+r["setup"]["args"],env=dict(os.environ,**r["setup"]["env"]),check=True)
    except Exception as e:
        print(json.dumps({"error":str(e)},ensure_ascii=False),file=sys.stderr);sys.exit(1)
