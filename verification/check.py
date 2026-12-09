#!/usr/bin/env python3
"""Offline integration: synthetic media only, no paid calls, no content-quality claim."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BUNDLE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("studio", BUNDLE / "short-drama-studio/scripts/studio.py")
studio = importlib.util.module_from_spec(spec)
spec.loader.exec_module(studio)


def expect_error(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except (ValueError, FileExistsError):
        return
    raise AssertionError("expected rejection: " + fn.__name__)


def main():
    output = BUNDLE / "verification"
    report = {"purpose":"synthetic toolchain test, not a real short-drama acceptance", "checks":[]}
    check = report["checks"].append
    with tempfile.TemporaryDirectory(prefix="drama-check-") as temp:
        root = Path(temp)
        p = root / "project"
        studio.init(str(p), "仅用于工具验证的色块与提示音", seconds=4, width=180, height=320, budget=2)
        data = {"shots":[{"id":"s001","duration":2,"visual_prompt":"red test frame","subtitle":"测试画面一"},
                         {"id":"s002","duration":2,"visual_prompt":"blue test frame","subtitle":"测试画面二"}]}
        studio.plan(str(p), data)
        expect_error(studio.plan, str(p), {"shots":[dict(data["shots"][0], duration=float("nan"))]})
        expect_error(studio.render, str(p))
        check("invalid plan and missing media rejected")
        for idx, color in enumerate(("red", "blue"), 1):
            pic, snd = root / (str(idx)+".png"), root / (str(idx)+".wav")
            studio.command(["ffmpeg","-v","error","-y","-f","lavfi","-i","color=c=%s:s=180x320"%color,"-frames:v","1",str(pic)])
            studio.command(["ffmpeg","-v","error","-y","-f","lavfi","-i","sine=frequency=440:duration=1.8","-c:a","pcm_s16le",str(snd)])
            studio.asset(str(p), str(pic), "visual", "s00"+str(idx), "test-generated color", "synthetic test only")
            studio.asset(str(p), str(snd), "voice", "s00"+str(idx), "test-generated sine", "synthetic test only")
        clip = root/"blue.mp4"
        studio.command(["ffmpeg","-v","error","-y","-f","lavfi","-i","color=c=blue:s=180x320:r=24:d=2","-c:v","libx264","-pix_fmt","yuv420p",str(clip)])
        studio.asset(str(p),str(clip),"visual","s002","test-generated video","synthetic test only")
        studio.asset(str(p),str(root/"2.wav"),"music",source="test-generated sine music",rights="synthetic test only")
        result = studio.render(str(p))
        assert studio.qa(str(p))["passed"]
        expect_error(studio.deliver, str(p))
        check("MP4 + Chinese SRT + per-shot audio rendered and decoded; burned="+str(result["subtitles_burned"]))
        check("delivery refused before actual content review")
        review = {"reviewer":"test-fixture", "mode":"self", "checks":{k:{"result":"not_run","evidence":"synthetic test, no content review"} for k in studio.CHECKS}}
        studio.review(str(p), review)
        expect_error(studio.deliver, str(p))
        check("not_run cannot be delivered")
        # Exercise the state transition with explicitly labelled synthetic assertions.
        for v in review["checks"].values():
            v.update(result="pass", evidence="synthetic state-transition fixture only, not real content approval")
        studio.review(str(p), review)
        assert studio.deliver(str(p))["stage"] == "delivered"
        changed = json.loads(json.dumps(data))
        changed["shots"][0]["subtitle"] = "局部修改"
        studio.plan(str(p), changed)
        assert studio.status(str(p))["active_export"] is None
        assert studio.status(str(p))["missing_visuals"] == ["s001"]
        expect_error(studio.deliver, str(p))
        check("local edit invalidates export, approval and affected assets")
        # Re-register affected media and ensure external file edits cannot reuse an old export.
        studio.asset(str(p), str(root/"1.png"), "visual", "s001", "test", "synthetic")
        studio.asset(str(p), str(root/"1.wav"), "voice", "s001", "test", "synthetic")
        result = studio.render(str(p))
        assert studio.qa(str(p))["passed"]
        test_video = output / "合成链路测试-非真实短剧.mp4"
        import shutil
        shutil.copy2(result["video"], test_video)
        shutil.copy2(result["subtitles"], output / "合成链路测试.srt")
        state = studio.read(p/"project.json")
        media = p/state["assets"]["s001:visual"]["path"]
        original = media.read_bytes()
        media.write_bytes(original+b"changed")
        expect_error(studio.qa, str(p))
        media.write_bytes(original)
        check("external asset tampering rejected")
        # Local gateway exercises idempotency, uncertain submission recovery and budget reservations.
        remote = {"posts":0, "jobs":{}}
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def send(self, code, data):
                body=json.dumps(data).encode()
                self.send_response(code); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(body)
            def do_POST(self):
                body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                key=self.headers["Idempotency-Key"]
                remote["posts"]+=1
                remote["jobs"][key]=body
                if key=="uncertain":
                    self.send(503,{"error":"response lost after creation"})
                else:
                    self.send(200,{"id":key})
            def do_GET(self):
                if self.path=="/asset.png":
                    self.send_response(200); self.end_headers(); self.wfile.write((root/"1.png").read_bytes()); return
                key=self.path.rsplit("/",1)[-1]
                if key not in remote["jobs"]:
                    self.send(404,{}); return
                self.send(200,{"id":key,"status":"succeeded","actual_cost":.2,"currency":"CNY", "asset_url":"http://127.0.0.1:%s/asset.png"%server.server_port})
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        try:
            studio.write(p/"provider.json",{"base_url":"http://127.0.0.1:%s"%server.server_port,"currency":"CNY"})
            args=dict(shot="s001",kind="visual",model="local-test",prompt="test",max_cost=.5,approval="offline test only",request_key="first")
            studio.submit(str(p),**args); studio.submit(str(p),**args)
            assert remote["posts"]==1
            assert studio.poll(str(p),"first")["status"]=="succeeded"
            studio.fetch(str(p),"first","synthetic test")
            args["request_key"]="uncertain"
            assert studio.submit(str(p),**args)["status"]=="unknown"
            studio.submit(str(p),**args)
            assert remote["posts"]==2
            assert studio.poll(str(p),"uncertain")["status"]=="succeeded"
            conflict=dict(args,prompt="different request")
            expect_error(studio.submit,str(p),**conflict)
            args.update(request_key="too-expensive",max_cost=2)
            expect_error(studio.submit,str(p),**args)
            assert remote["posts"]==2
            check("gateway submit/poll/fetch, idempotency, uncertain recovery and budget gate")
            revised=json.loads(json.dumps(changed))
            revised["shots"][0]["visual_prompt"]="changed after job was submitted"
            studio.plan(str(p),revised)
            expect_error(studio.fetch,str(p),"uncertain","synthetic test")
            check("late generation result cannot overwrite a revised shot")
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=2)
        # Real stdio subprocess: initialize, discovery, tool call, path boundary and unknown tool.
        env=dict(os.environ,STUDIO_PROJECTS_ROOT=str(root))
        requests=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25"}},
                  {"jsonrpc":"2.0","method":"notifications/initialized"},
                  {"jsonrpc":"2.0","id":2,"method":"tools/list"},
                  {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"studio_status","arguments":{"path":str(p)}}},
                  {"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"studio_status","arguments":{"path":"/tmp/outside-root"}}},
                  {"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"wrong_status","arguments":{"path":str(p)}}}]
        proc=subprocess.run([sys.executable,str(BUNDLE/"short-drama-studio/scripts/mcp_server.py")],input="\n".join(map(json.dumps,requests))+"\n",env=env,capture_output=True,text=True,check=True)
        responses=[json.loads(x) for x in proc.stdout.splitlines()]
        assert len(responses)==5 and len(responses[1]["result"]["tools"])==18
        assert not responses[2]["result"]["isError"]
        assert responses[3]["result"]["isError"] and responses[4]["result"]["isError"]
        check("MCP stdio initialize, tool discovery, execution and path boundary")
        studio.usage(str(p),"producer","unknown")
        assert studio.status(str(p))["tokens"]["unknown_records"]==1
        check("unknown token usage remains unknown")
        install_spec=importlib.util.spec_from_file_location("studio_installer",BUNDLE/"install.py")
        installer=importlib.util.module_from_spec(install_spec); install_spec.loader.exec_module(installer)
        sandbox=root/"installer"
        sandbox.mkdir()
        import shutil
        shutil.copytree(BUNDLE/"short-drama-studio",sandbox/"short-drama-studio",ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(BUNDLE/"adapters",sandbox/"adapters",ignore=shutil.ignore_patterns("__pycache__"))
        installer.BASE=sandbox
        for platform in ("codex","kimi","deepseek","workbuddy"):
            user=sandbox/platform
            if platform=="deepseek":
                profile=user/".dsh/profiles/desktop/package.json"
                installer.put(profile,{"private":True,"dsh":{"profile":{"bundles":["@deepseek-ai/dsh-base"]}}})
            result=installer.install(platform,str(user/"skills"),str(root/"films"),user_home=str(user))
            assert Path(result["skill"]).joinpath("scripts/studio.py").is_file()
            cfg=json.loads(Path(result["mcp_fragment"]).read_text())
            assert Path(cfg["mcpServers"]["short-drama-studio"]["args"][0]).is_file()
            again=installer.install(platform,str(user/"skills"),str(root/"films"),user_home=str(user))
            assert again["mcp_state"] in ("configured","already_configured")
            skill=Path(result["skill"])/"SKILL.md"
            skill.write_text(skill.read_text()+"\nuser change\n")
            expect_error(installer.install,platform,str(user/"skills"),user_home=str(user))
        check("four platform configuration generators, configuration merge, safe upgrade and local edit preservation")
    report.update(passed=True, at=studio.now(), python=sys.version.split()[0], platform_integration="not_run", real_generation="not_run", real_content_review="not_run")
    studio.write(output/"report.json",report)
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
