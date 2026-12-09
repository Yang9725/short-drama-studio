#!/usr/bin/env python3
"""Loopback-only model settings UI. Keys never sent to the host chat or repository."""
import argparse
from contextlib import contextmanager
import errno
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
import urllib.request
import webbrowser
import models
import studio

HTML = r'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>短剧工作室 · 模型设置</title>
<style>body{font:16px/1.7 system-ui;background:#111b26;color:#e8eff5;margin:0}main{max-width:960px;margin:40px auto;padding:24px}h1{color:#f3bb63}section{padding:22px;margin:18px 0;border:1px solid #344455;border-radius:16px}label{display:block;margin:12px 0}input,select{box-sizing:border-box;width:100%;padding:10px;border:1px solid #647483;border-radius:6px;background:#1b2a39;color:#fff}button{padding:10px 18px;margin:8px 8px 8px 0;border:0;border-radius:8px;background:#f3bb63;color:#111b26;cursor:pointer}.row{display:grid;grid-template-columns:1fr 1fr;gap:15px}.muted{color:#a9b7c3}pre{white-space:pre-wrap}a{color:#f3bb63}@media(max-width:600px){.row{grid-template-columns:1fr}}</style>
<main><h1>短剧工作室 · 模型设置</h1><p>默认由当前平台的会话模型完成文字创作，无需另外填写 API Key。需要独立模型时再配置；密钥只保存在本机。当前平台的计费规则仍然适用，保存设置不会调用模型。</p>
<section><h2>默认文字模型</h2><label>执行方式<select id="execution"><option value="host">当前平台模型（无需额外配置）</option><option value="custom">自定义 API 模型</option></select></label><p class="muted">平台模型由当前对话执行角色任务，不复制平台密钥，也不在这里切换平台的模型。已有自定义配置会保留。</p></section>
<details id="custom-services"><summary>自定义文字服务（可选）</summary><ol><li>点“添加文字服务”，给服务起一个英文名称，再填写服务地址、模型名称和 API Key。</li><li>所有角色都想使用它：将上方执行方式选为“自定义 API 模型”，并在下方选择“默认文字服务”。只换一个角色：在该角色选择“自定义 API”和对应服务。</li><li>点页面底部“保存设置”。以后想恢复，在默认或对应角色选择“当前平台模型”，再保存。</li></ol><p class="muted">地址、模型名称和密钥从你选择的模型服务商控制台获取。没有这些资料时，可以继续使用当前平台模型；不确定某项怎么填，可向助手提问，密钥不要发到聊天里。</p><section><h2>文字模型服务</h2><p class="muted">支持兼容 Chat Completions 的接口。接口根地址通常包含 /v1，以服务商文档为准。</p><div id="profiles"></div><button id="add">添加文字服务</button><label>默认文字服务<select id="default"></select></label></section></details>
<section><h2>八角色模型分配</h2><p class="muted">勾选需要的角色；关闭的角色不会执行。角色默认跟随上方执行方式，也可以单独选择当前平台或自定义 API。只做剧本和分镜时，可关闭声音师、剪辑师，生成服务保持关闭；交付范围也可以在每次需求中指定。</p><div id="roles"></div></section>
<section><h2>图片、视频和配音</h2><p class="muted">只做剧本、分镜和制作方案时不用填写本区。也可以使用当前会话实际可用的平台生成工具，然后登记素材。视频可选择火山方舟 ark（根地址填至 /api/v3）或兼容异步网关。普通聊天接口不能生成视频。</p><div id="media"></div></section>
<section><div class="row"><label>单次文字输出上限<input id="max" type="number" min="64" max="32000"></label><label>请求超时（秒）<input id="timeout" type="number" min="10" max="1800"></label></div><button id="save">保存设置</button><pre id="result" role="status"></pre></section></main>
<script>
const token=location.hash.slice(1); let cfg; const names={producer:'制片人',writer:'编剧',director:'导演',artist:'美术师',storyboard:'分镜师',sound:'声音师',editor:'剪辑师',reviewer:'成片质检'};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function api(path,data){const r=await fetch(path,{method:data?'POST':'GET',headers:{'Authorization':'Bearer '+token,'Content-Type':'application/json'},body:data?JSON.stringify(data):undefined});const j=await r.json();if(!r.ok)throw Error(j.error||'请求失败');return j}
function options(current,blank){return (blank?'<option value="">继承默认自定义服务</option>':'<option value="">请选择（仅自定义 API 使用）</option>')+Object.keys(cfg.profiles).map(k=>`<option value="${esc(k)}" ${k===current?'selected':''}>${esc(k)}</option>`).join('')}
function draw(){document.querySelector('#profiles').innerHTML=Object.entries(cfg.profiles).map(([k,p])=>`<section data-profile="${esc(k)}"><strong>${esc(k)}</strong><label>接口根地址<input data-field="base_url" value="${esc(p.base_url)}" placeholder="https://api.example.com/v1"></label><div class="row"><label>默认模型名称<input data-field="model" value="${esc(p.model)}"></label><label>API Key ${p.key_configured?'（已保存，留空保留）':''}<input data-field="key" type="password" autocomplete="new-password"></label></div><label>或使用密钥环境变量名（可选）<input data-field="api_key_env" value="${esc(p.api_key_env)}"></label><button data-delete="${esc(k)}">删除此服务</button></section>`).join('');
document.querySelector('#execution').value=cfg.default_execution;
document.querySelector('#custom-services').open=cfg.default_execution==='custom'||Object.keys(cfg.profiles).length>0;
document.querySelector('#default').innerHTML=options(cfg.default_profile,false);
document.querySelector('#roles').innerHTML=Object.entries(names).map(([k,n])=>`<div class="row" data-role="${k}"><label><input data-field="enabled" type="checkbox" style="width:auto" ${cfg.roles[k].enabled!==false?'checked':''}> 开启${n}</label><label>执行方式<select data-field="execution">${Object.entries({inherit:'跟随默认',host:'当前平台模型',custom:'自定义 API'}).map(([v,label])=>`<option value="${v}" ${cfg.roles[k].execution===v?'selected':''}>${label}</option>`).join('')}</select></label><label>${n} · 自定义服务<select data-field="profile">${options(cfg.roles[k].profile,true)}</select></label><label>模型覆盖（可留空）<input data-field="model" value="${esc(cfg.roles[k].model)}"></label></div>`).join('');
document.querySelector('#media').innerHTML=['image','video','speech'].map(k=>{const p=cfg.media[k]||{};return `<section data-media="${k}"><h3>${{image:'图片',video:'视频',speech:'配音'}[k]}</h3><label><input data-field="enabled" type="checkbox" style="width:auto" ${p.enabled?'checked':''}> 启用自配服务</label><label>协议<select data-field="protocol">${(k==='video'?['ark','gateway']:k==='speech'?['speech','gateway']:['images','gateway']).map(v=>`<option ${p.protocol===v?'selected':''}>${v}</option>`).join('')}</select></label><label>接口根地址<input data-field="base_url" value="${esc(p.base_url)}"></label><div class="row"><label>模型名称<input data-field="model" value="${esc(p.model)}"></label><label>API Key ${p.key_configured?'（已保存）':''}<input data-field="key" type="password" autocomplete="new-password"></label></div><label>密钥环境变量名（可选）<input data-field="api_key_env" value="${esc(p.api_key_env)}"></label><label>计费币种<input data-field="currency" value="${esc(p.currency||'CNY')}"></label>${k==='speech'?`<label>声音名称<input data-field="voice" value="${esc(p.voice)}" placeholder="服务商支持的声音 ID"></label>`:''}</section>`}).join('');
refreshRouting();document.querySelectorAll('[data-role] [data-field=execution]').forEach(e=>e.onchange=()=>{collect();refreshRouting();if(e.value==='custom')document.querySelector('#custom-services').open=true});
document.querySelector('#max').value=cfg.max_output_tokens;document.querySelector('#timeout').value=cfg.request_timeout;
document.querySelectorAll('[data-delete]').forEach(b=>b.onclick=()=>{collect();delete cfg.profiles[b.dataset.delete];if(cfg.default_profile===b.dataset.delete)cfg.default_profile='';for(const r of Object.values(cfg.roles))if(r.profile===b.dataset.delete)r.profile='';draw()})}
function refreshRouting(){document.querySelectorAll('[data-role]').forEach(n=>{const r=cfg.roles[n.dataset.role],mode=r.execution==='inherit'?cfg.default_execution:r.execution;n.querySelectorAll('[data-field=profile],[data-field=model]').forEach(e=>e.disabled=mode!=='custom')})}
document.querySelector('#execution').onchange=()=>{collect();refreshRouting();if(cfg.default_execution==='custom')document.querySelector('#custom-services').open=true};
function fields(node){const out={};node.querySelectorAll('[data-field]').forEach(e=>out[e.dataset.field]=e.type==='checkbox'?e.checked:e.value.trim());return out}
function collect(){cfg.keys=cfg.keys||{};document.querySelectorAll('[data-profile]').forEach(n=>{const v=fields(n),k=n.dataset.profile;if(v.key)cfg.keys['profile:'+k]=v.key;delete v.key;cfg.profiles[k]={...cfg.profiles[k],...v}});cfg.default_execution=document.querySelector('#execution').value;cfg.default_profile=document.querySelector('#default').value;document.querySelectorAll('[data-role]').forEach(n=>cfg.roles[n.dataset.role]=fields(n));document.querySelectorAll('[data-media]').forEach(n=>{const v=fields(n),k=n.dataset.media;if(v.key)cfg.keys['media:'+k]=v.key;delete v.key;cfg.media[k]={...cfg.media[k],...v}});cfg.max_output_tokens=Number(document.querySelector('#max').value);cfg.request_timeout=Number(document.querySelector('#timeout').value)}
document.querySelector('#add').onclick=()=>{collect();const id=prompt('服务名称（英文、数字、横线，如 main）');if(!id||!/^[A-Za-z0-9_-]{1,40}$/.test(id)||cfg.profiles[id])return;cfg.profiles[id]={base_url:'',model:''};draw()};
document.querySelector('#save').onclick=async()=>{try{collect();const r=await api('/api/config',cfg);cfg=await api('/api/config');draw();document.querySelector('#result').textContent='设置已保存。\n'+JSON.stringify(r.roles,null,2)}catch(e){document.querySelector('#result').textContent=e.message}};
api('/api/config').then(x=>{cfg=x;draw()}).catch(e=>document.querySelector('#result').textContent='请使用安装工具提供的完整设置链接打开。'+e.message);
</script></html>'''


def make_server(port=0, token=None):
    token = token or secrets.token_urlsafe(32)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass
        def send(self, status, value, html=False):
            body = value.encode() if html else json.dumps(value, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8" if html else "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers(); self.wfile.write(body)
        def allowed(self):
            host = "127.0.0.1:%d" % self.server.server_port
            origin = self.headers.get("Origin")
            return self.headers.get("Host") == host and (not origin or origin == "http://" + host)
        def auth(self):
            return self.allowed() and secrets.compare_digest(self.headers.get("Authorization", ""), "Bearer " + token)
        def do_GET(self):
            if not self.allowed():
                self.send(403, {"error": "仅接受本机访问"}); return
            if self.path == "/":
                self.send(200, HTML, True); return
            if not self.auth():
                self.send(403, {"error": "缺少有效本机访问令牌"}); return
            if self.path == "/api/config":
                self.send(200, models.public_config()); return
            if self.path == "/api/health":
                self.send(200, {"ok": True}); return
            self.send(404, {"error": "不存在"})
        def do_POST(self):
            if not self.auth():
                self.send(403, {"error": "访问被拒绝"}); return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 128 * 1024:
                    raise ValueError("请求大小无效")
                data = json.loads(self.rfile.read(size))
                if self.path != "/api/config":
                    self.send(404, {"error": "不存在"}); return
                self.send(200, models.configure(data))
            except Exception as e:
                self.send(400, {"error": str(e)})
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    return server, token


@contextmanager
def launch_lock(root):
    # Kernel locks are released on process exit, including an interrupted agent.
    # Keep the lock file: unlinking it could let waiters lock different inodes.
    with open(root / ".setup-launch.lock", "a+b") as f:
        os.chmod(f.name, 0o600)
        if os.name == "nt":
            import msvcrt
            if f.tell() == 0:
                f.write(b"0"); f.flush()
            def lock():
                f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            def unlock():
                f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            def lock():
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            def unlock():
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        deadline = time.monotonic() + 12
        while True:
            try:
                lock(); break
            except OSError as e:
                if e.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                    raise
                if time.monotonic() >= deadline:
                    raise ValueError("另一个设置请求正在处理中，请稍后使用同一个设置链接") from e
                time.sleep(.05)
        try:
            yield
        finally:
            unlock()


def healthy_session(state_file):
    try:
        state = studio.read(state_file)
        req = urllib.request.Request(state["url"].split("#")[0] + "api/health", headers={"Authorization": "Bearer " + state["token"]})
        with urllib.request.urlopen(req, timeout=.3) as r:
            if json.loads(r.read())["ok"]:
                return state
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def launch(open_browser=False, reopen=False):
    if not isinstance(open_browser, bool) or not isinstance(reopen, bool):
        raise ValueError("打开设置页的开关必须为布尔值")
    root = models.home(); root.mkdir(parents=True, exist_ok=True)
    os.chmod(root, 0o700)
    state_file = root / "setup-session.json"
    with launch_lock(root):
        state = healthy_session(state_file)
        if state is None:
            with open(root / "setup.log", "ab") as log:
                process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--serve"],
                    stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
            for _ in range(40):
                state = healthy_session(state_file)
                if state is not None:
                    break
                if process.poll() is not None:
                    break
                time.sleep(.1)
            if state is None:
                raise ValueError("设置服务未启动，请查看本地 setup.log")
        action = "not_requested"
        if open_browser or reopen:
            if state.get("browser_open_attempted") and not reopen:
                action = "reused"
            else:
                # Persist before calling the OS so an interrupted client cannot
                # repeat the same browser launch. Failure offers a manual link.
                state["browser_open_attempted"] = True
                state["browser_opened"] = False
                studio.write(state_file, state)
                try:
                    state["browser_opened"] = bool(webbrowser.open(state["url"]))
                except Exception:
                    pass
                studio.write(state_file, state)
                action = "open_requested" if state["browser_opened"] else "manual_link"
        notes = {
            "not_requested": "仅返回设置链接，未打开浏览器。",
            "open_requested": "已向系统发送一次打开请求，助手不要再次打开此链接。",
            "reused": "沿用同一个设置链接，未重复打开。若页面已关闭，请点击链接或明确说“重新打开短剧工作室模型设置”。",
            "manual_link": "自动打开未确认成功，请用户点击设置链接；助手不要重复执行打开命令。"
        }
        return {"url": state["url"], "browser_action": action, "browser_opened": state.get("browser_opened", False),
                "note": notes[action] + "密钥只填在本机页面，不要发到聊天中。"}


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--serve", action="store_true"); p.add_argument("--open", action="store_true")
    p.add_argument("--reopen", action="store_true", help="用户明确要求重新打开已关闭的设置页时使用")
    ns = p.parse_args()
    if ns.serve:
        server, token = make_server()
        url = "http://127.0.0.1:%d/#%s" % (server.server_port, token)
        models.home().mkdir(parents=True, exist_ok=True)
        state_file = models.home() / "setup-session.json"
        studio.write(state_file, {"url": url, "token": token, "pid": os.getpid()}); os.chmod(state_file, 0o600)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
            if state_file.exists() and studio.read(state_file).get("token") == token:
                state_file.unlink(missing_ok=True)
    else:
        result = launch(open_browser=ns.open, reopen=ns.reopen)
        print(json.dumps(result, ensure_ascii=False))
