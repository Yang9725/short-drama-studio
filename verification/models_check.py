#!/usr/bin/env python3
"""Offline model setup, real HTTP wire formats and installer integration checks."""
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import urllib.request
import urllib.error

BUNDLE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BUNDLE/"short-drama-studio/scripts"))
import studio
import models
import setup_ui
import mcp_server


def must_fail(fn,*args,**kwargs):
    try: fn(*args,**kwargs)
    except (ValueError,urllib.error.HTTPError): return
    raise AssertionError("Expected failure: "+fn.__name__)


def main():
    checks=[]
    original_home=os.environ.get("SHORT_DRAMA_HOME")
    with tempfile.TemporaryDirectory(prefix="studio-models-") as temp:
        root=Path(temp);os.environ["SHORT_DRAMA_HOME"]=str(root/"settings")
        assert not any(v["configured"] for v in models.routes().values())
        checks.append("no bundled models or API credentials")
        assert all(v["execution"] == "host" and v["ready"] and v["model"] is None for v in models.routes().values())
        overview=models.overview()
        assert overview["user_guidance"] and overview["platform_media_tools"]=="not_checked"
        assert not any(p["enabled"] for p in overview["media"].values())
        host_project=root/"host-project"
        studio.init(str(host_project),"host-only writing")
        (host_project/"script.md").write_text("existing draft",encoding="utf-8")
        before_state=(host_project/"project.json").read_bytes()
        handoff=studio.role_run(str(host_project),"writer","revise the ending",files=["script.md"])
        assert handoff["execution"]=="host" and handoff["status"]=="awaiting_host"
        assert "existing draft" in handoff["task"] and handoff["instructions"]
        assert "content" not in handoff and "file" not in handoff
        assert (host_project/"project.json").read_bytes()==before_state
        assert not list((host_project/"jobs").iterdir())
        assert not (models.home()/"config.json").exists()
        assert not (models.home()/"secrets.json").exists()
        old_root=mcp_server.ROOT;mcp_server.ROOT=root.resolve()
        try:
            response=mcp_server.respond({"method":"tools/call","params":{"name":"studio_role_run","arguments":{"path":str(host_project),"role":"writer","prompt":"write a scene"}}})
            assert not response["isError"] and json.loads(response["content"][0]["text"])["status"]=="awaiting_host"
            routes=mcp_server.respond({"method":"tools/call","params":{"name":"studio_models"}})
            assert json.loads(routes["content"][0]["text"])["default_execution"]=="host"
        finally:mcp_server.ROOT=old_root
        cfg=models.defaults();cfg["roles"]["writer"]["enabled"]=False
        models.configure(cfg)
        must_fail(studio.role_run,str(host_project),"writer","must stay disabled")
        cfg["roles"]["writer"]["enabled"]=True
        cfg["roles"]["writer"]["execution"]="custom"
        models.configure(cfg)
        assert not models.routes()["writer"]["ready"]
        must_fail(studio.role_run,str(host_project),"writer","no silent host fallback","test")
        checks.append("default host handoff through CLI/MCP without credentials, fabricated outputs or usage; disabled and incomplete custom routes blocked")
        calls=[]
        pic=root/"test.png";voice=root/"test.mp3";clip=root/"test.mp4"
        studio.command(["ffmpeg","-v","error","-y","-f","lavfi","-i","color=c=yellow:s=180x320","-frames:v","1",str(pic)])
        studio.command(["ffmpeg","-v","error","-y","-f","lavfi","-i","sine=frequency=440:duration=1","-c:a","libmp3lame",str(voice)])
        studio.command(["ffmpeg","-v","error","-y","-f","lavfi","-i","color=c=blue:s=180x320:r=24:d=4","-c:v","libx264",str(clip)])
        class Provider(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def send(self,obj):
                data=json.dumps(obj).encode();self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers();self.wfile.write(data)
            def do_POST(self):
                body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                calls.append((self.path,body,self.headers.get("Authorization")))
                if self.path.endswith("/chat/completions"):
                    self.send({"choices":[{"message":{"content":"原创测试草稿"}}],"usage":{"prompt_tokens":12,"completion_tokens":6}})
                elif self.path.endswith("/images/generations"):
                    self.send({"data":[{"b64_json":base64.b64encode(pic.read_bytes()).decode()}]})
                elif self.path.endswith("/audio/speech"):
                    self.send_response(200);self.end_headers();self.wfile.write(voice.read_bytes())
                elif self.path.endswith("/contents/generations/tasks"):
                    self.send({"id":"ark-test-1"})
                else:self.send_error(404)
            def do_GET(self):
                if self.path.endswith("/models"):self.send({"data":[{"id":"user-chosen-model"}]})
                elif self.path.endswith("/contents/generations/tasks/ark-test-1"):
                    self.send({"id":"ark-test-1","status":"succeeded","content":{"video_url":"http://127.0.0.1:%d/video.mp4"%server.server_port}})
                elif self.path=="/video.mp4":
                    assert not self.headers.get("Authorization")
                    self.send_response(200);self.end_headers();self.wfile.write(clip.read_bytes())
                else:self.send_error(404)
        server=ThreadingHTTPServer(("127.0.0.1",0),Provider)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        ui,token=setup_ui.make_server();ui_thread=threading.Thread(target=ui.serve_forever,daemon=True);ui_thread.start()
        ui_base="http://127.0.0.1:%d"%ui.server_port
        try:
            must_fail(urllib.request.urlopen,ui_base+"/api/config")
            base="http://127.0.0.1:%d/v1"%server.server_port
            cfg=models.defaults()
            cfg["default_execution"]="custom"
            cfg["profiles"]={"main":{"base_url":base,"model":"user-main"},"creative":{"base_url":base,"model":"user-creative"}}
            cfg["default_profile"]="main";cfg["roles"]["writer"]={"profile":"creative","model":"user-writer-override"}
            cfg["media"]={"image":{"enabled":True,"protocol":"images","base_url":base,"model":"user-image"},
                          "speech":{"enabled":True,"protocol":"speech","base_url":base,"model":"user-voice","voice":"user-speaker"},
                          "video":{"enabled":True,"protocol":"ark","base_url":base,"model":"user-video"}}
            cfg["keys"]={"profile:main":"offline-secret-main","profile:creative":"offline-secret-creative", "media:image":"offline-image-key", "media:speech":"offline-speech-key","media:video":"offline-video-key"}
            request=urllib.request.Request(ui_base+"/api/config",data=json.dumps(cfg).encode(),headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"})
            with urllib.request.urlopen(request) as r:assert json.loads(r.read())["saved"]
            assert not calls
            request=urllib.request.Request(ui_base+"/api/config",headers={"Authorization":"Bearer "+token})
            with urllib.request.urlopen(request) as r:
                public=json.loads(r.read());assert "offline-secret" not in json.dumps(public)
            before=len(calls);overview=models.overview()
            assert "offline-secret" not in json.dumps(overview)
            assert overview["roles"]["writer"]["model"]=="user-writer-override"
            assert overview["media"]["video"]["enabled"] and len(calls)==before
            checks.append("beginner model guidance reflects actual routes and media switches, without credentials or provider calls")
            request=urllib.request.Request(ui_base+"/api/config",headers={"Authorization":"Bearer "+token,"Origin":"https://untrusted.example"})
            must_fail(urllib.request.urlopen,request)
            assert (models.home()/"secrets.json").stat().st_mode&0o777==0o600
            checks.append("loopback settings save, secret redaction, 0600 permissions, origin/token checks; zero provider calls on save")
            assert models.routes()["writer"]["model"]=="user-writer-override"
            assert models.routes()["director"]["model"]=="user-main"
            # Explicit host execution must ignore even a configured custom route.
            mixed=json.loads(json.dumps(cfg));mixed["roles"]["writer"]["execution"]="host"
            models.configure(mixed);before=len(calls)
            assert studio.role_run(str(host_project),"writer","use current conversation")["status"]=="awaiting_host"
            assert models.routes()["writer"]["model"] is None and len(calls)==before
            # Old configurations retain API routing without silently rewriting disk.
            legacy=json.loads(json.dumps(cfg));legacy.pop("default_execution");legacy.pop("keys")
            for route in legacy["roles"].values():route.pop("execution",None)
            studio.write(models.home()/"config.json",legacy)
            before_config=(models.home()/"config.json").read_bytes()
            assert models.routes()["writer"]["execution"]=="custom"
            assert models.routes()["director"]["execution"]=="custom"
            assert models.routes()["writer"]["model"]=="user-writer-override"
            assert (models.home()/"config.json").read_bytes()==before_config
            models.configure(cfg)
            must_fail(studio.role_run,str(host_project),"writer","custom needs approval")
            checks.append("mixed host/custom routes and read-only legacy migration preserve custom models and keys")
            assert models.catalog("main")["models"]==["user-chosen-model"]
            cfg["roles"]["writer"]["enabled"]=False
            models.configure(cfg)
            before=len(calls)
            must_fail(models.role_run,str(root/"unused"),"writer","不应调用","test")
            assert len(calls)==before
            assert models.routes()["writer"]["enabled"] is False
            cfg["roles"]["writer"]["enabled"]=True
            models.configure(cfg)
            checks.append("disabled role rejected before provider call; explicit re-enable restores routing")
            project=root/"project";studio.init(str(project),"offline fixture",seconds=4,width=180,height=320,budget=10)
            studio.plan(str(project),{"shots":[{"id":"s001","duration":4,"visual_prompt":"fixture","subtitle":"测试"}]})
            cfg["default_execution"]="host";cfg["roles"]["writer"]["execution"]="custom"
            models.configure(cfg)
            assert models.routes()["director"]["execution"]=="host"
            result=studio.role_run(str(project),"writer","写一个动作化转折","offline test")
            assert result["content"]=="原创测试草稿" and calls[-1][1]["model"]=="user-writer-override"
            assert calls[-1][2]=="Bearer offline-secret-creative"
            assert studio.status(str(project))["tokens"]["input_known"]==12
            checks.append("actual role-specific HTTP model routing and exact reported token usage")
            studio.media_generate(str(project),"image","fixture","offline", "image-1",1,shot="s001",rights="synthetic")
            studio.media_generate(str(project),"speech","测试配音","offline", "voice-1",1,shot="s001",rights="synthetic")
            before=len(calls)
            studio.media_generate(str(project),"speech","测试配音","offline", "voice-1",1,shot="s001",rights="synthetic")
            assert len(calls)==before
            state=studio.read(project/"project.json");reference=state["assets"]["s001:visual"]["path"]
            studio.media_generate(str(project),"video","fixture","offline","video-1",1,shot="s001",reference_files=[reference])
            assert calls[-1][1]["content"][1]["image_url"]["url"].startswith("data:image/png;base64,")
            assert studio.media_poll(str(project),"video-1")["status"]=="succeeded"
            studio.fetch(str(project),"video-1","synthetic")
            rendered=studio.render(str(project));assert studio.qa(str(project))["passed"]
            checks.append("configured image + speech + reference-image video task + polling + download + MP4 export")
            assert "offline-secret" not in json.dumps(studio.status(str(project)))
            checks.append("provider credentials not exposed in project status or download headers")
        finally:
            server.shutdown();server.server_close();thread.join(2)
            ui.shutdown();ui.server_close();ui_thread.join(2)
    if original_home is None:os.environ.pop("SHORT_DRAMA_HOME",None)
    else:os.environ["SHORT_DRAMA_HOME"]=original_home
    report={"passed":True,"at":studio.now(),"checks":checks,"real_paid_calls":0,"client_compatibility":"not inferred from these tests"}
    studio.write(BUNDLE/"verification/models-report.json",report)
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__":main()
