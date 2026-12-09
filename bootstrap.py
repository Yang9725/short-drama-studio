#!/usr/bin/env python3
"""Download a pinned GitHub source snapshot, then run its local installer."""
import argparse
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

REPOSITORY = "Yang9725/short-drama-studio"


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--platform",required=True,choices=("workbuddy","kimi","deepseek","codex","generic","qwen","iflow","qoder","codebuddy","codebuddy-ide","trae","trae-cn","qoder-cn","cherry","doubao"))
    p.add_argument("--ref",default="main");p.add_argument("--open-setup",action="store_true")
    p.add_argument("--mcp-config");p.add_argument("--user-home")
    ns=p.parse_args()
    if sys.version_info<(3,9):raise SystemExit("需要 Python 3.9+；请宿主使用其托管 Python 运行")
    if not all(c.isalnum() or c in "-_/ ." for c in ns.ref) or ".." in ns.ref or " " in ns.ref:
        raise SystemExit("无效版本引用")
    # Resolve branch/tag to immutable commit once so the downloaded tree cannot race a branch update.
    import urllib.parse
    req=urllib.request.Request("https://api.github.com/repos/"+REPOSITORY+"/commits/"+urllib.parse.quote(ns.ref,safe=""),headers={"Accept":"application/vnd.github+json"})
    with urllib.request.urlopen(req,timeout=30) as r: commit=json.loads(r.read())["sha"]
    with urllib.request.urlopen("https://codeload.github.com/"+REPOSITORY+"/zip/"+commit,timeout=60) as r:
        blob=r.read(16*1024*1024+1)
    if len(blob)>16*1024*1024:raise SystemExit("安装包超过大小限制")
    target=(Path(ns.user_home).expanduser().resolve() if ns.user_home else Path.home())/".short-drama-studio"/"sources"/commit
    if not (target/"install.py").is_file():
        with tempfile.TemporaryDirectory(prefix="drama-install-") as temp:
            with zipfile.ZipFile(io.BytesIO(blob)) as z:
                if sum(x.file_size for x in z.infolist())>64*1024*1024:raise SystemExit("解压大小超过限制")
                base=Path(temp).resolve()
                for f in z.infolist():
                    dest=(base/f.filename).resolve()
                    if not dest.is_relative_to(base) or (f.external_attr>>16)&0o170000==0o120000:
                        raise SystemExit("安装包包含不安全路径")
                z.extractall(temp)
            candidates=list(Path(temp).glob("*/install.py"))
            if len(candidates)!=1:raise SystemExit("安装包结构异常")
            source=candidates[0].parent
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copytree(source,target)
    command=[sys.executable,str(target/"install.py"),"--platform",ns.platform]
    if ns.mcp_config:command.extend(["--mcp-config",ns.mcp_config])
    if ns.user_home:command.extend(["--user-home",ns.user_home])
    if ns.open_setup:command.append("--open-setup")
    subprocess.run(command,check=True)


if __name__=="__main__":main()
