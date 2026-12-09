#!/usr/bin/env python3
"""Portable short-drama production engine. Python >=3.9; ffmpeg/ffprobe for media."""
import argparse
import contextlib
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import uuid

VERSION = "0.4.2"
KINDS = ("visual", "voice", "music")
CHECKS = ("story", "continuity", "visual", "audio", "subtitles")


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".write-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def number(value, label, low=0, high=1000000):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError("%s 必须是 %s..%s 的有限数字" % (label, low, high))
    return value


def command(args, timeout=1800):
    result = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise ValueError("命令失败: %s\n%s" % (args[0], result.stderr[-2500:]))
    return result.stdout


def probe(path):
    return json.loads(command(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], 30))


def duration(info):
    return float(info.get("format", {}).get("duration", 0))


def local(root, relative):
    p = (root / relative).resolve()
    if not p.is_relative_to(root.resolve()):
        raise ValueError("素材路径超出项目目录")
    return p


@contextlib.contextmanager
def project(path):
    root = Path(path).expanduser().resolve()
    lock = root / ".studio.lock"
    fd = None
    try:
        fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, json.dumps({"pid": os.getpid(), "at": now()}).encode())
        yield root, read(root / "project.json")
    except FileExistsError:
        raise ValueError("项目正在写入；如上次进程异常结束，确认进程已退出后移除 .studio.lock")
    finally:
        if fd is not None:
            os.close(fd)
            lock.unlink(missing_ok=True)


def save(root, state):
    state["updated_at"] = now()
    write(root / "project.json", state)


def invalidate(state):
    state["active_export"] = None
    state["qa"] = None
    state["review"] = None
    state["delivered_at"] = None


def shots(root):
    return read(root / "plan.json")["shots"] if (root / "plan.json").exists() else []


def missing(state, plan):
    return [s["id"] for s in plan if not state["assets"].get(s["id"] + ":visual") or state["assets"][s["id"] + ":visual"].get("stale")]


def stage(root, state):
    plan = shots(root)
    if state.get("delivered_at"):
        return "delivered"
    if not plan:
        return "planning"
    if missing(state, plan):
        return "assets_pending"
    if not state.get("active_export"):
        return "ready_to_render"
    if state.get("review") and any(v["result"] == "fail" for v in state["review"]["checks"].values()):
        return "changes_requested"
    return "review_pending"


def init(path, requirement, seconds=30, width=720, height=1280, budget=None, currency="CNY"):
    number(seconds, "seconds", 1, 3600)
    for v in (width, height):
        if not isinstance(v, int) or v < 64 or v > 4096 or v % 2:
            raise ValueError("画幅必须是 64..4096 的偶数整数")
    if not requirement.strip():
        raise ValueError("需求不能为空")
    if budget is not None:
        number(budget, "budget")
    root = Path(path).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=False)
    for d in ("assets", "exports", "jobs"):
        (root / d).mkdir()
    write(root / "brief.json", {"requirement": requirement, "target_seconds": seconds, "width": width, "height": height, "fps": 24,
                                 "language": "zh-CN", "style": "原创漫剧（暂定）", "max_characters": 2, "max_scenes": 2,
                                 "assumptions": ["未指定参数为暂定，制作中可修订"], "budget": budget, "currency": currency})
    save(root, {"schema_version": 1, "engine_version": VERSION, "id": str(uuid.uuid4()), "created_at": now(),
                "assets": {}, "jobs": {}, "usage": [], "active_export": None, "qa": None, "review": None, "delivered_at": None})
    return {"project": str(root), "stage": "planning", "next": "编写 script.md、bible.json，并导入 plan.json"}


def status(path):
    root = Path(path).expanduser().resolve()
    state = read(root / "project.json")
    brief = read(root / "brief.json")
    plan = shots(root)
    held = sum(j["reserved_cost"] for j in state["jobs"].values() if j["status"] not in ("failed", "cancelled"))
    actual = sum(j["actual_cost"] for j in state["jobs"].values() if j.get("actual_cost") is not None)
    known = [u for u in state["usage"] if u["input_tokens"] is not None and u["output_tokens"] is not None]
    return {"project": str(root), "stage": stage(root, state), "shot_count": len(plan), "missing_visuals": missing(state, plan),
            "stale_assets": [k for k, a in state["assets"].items() if a.get("stale")],
            "active_export": state["active_export"], "jobs": {k: j["status"] for k, j in state["jobs"].items()},
            "cost": {"currency": brief["currency"], "budget": brief["budget"], "reserved_upper_bound": held, "actual_known": actual,
                     "unknown_final_count": sum(j.get("actual_cost") is None for j in state["jobs"].values())},
            "tokens": {"input_known": sum(u["input_tokens"] for u in known), "output_known": sum(u["output_tokens"] for u in known),
                       "unknown_records": len(state["usage"]) - len(known), "record_count": len(state["usage"])},
            "blocked": state.get("blocked")}


def plan(path, data):
    entries = data.get("shots")
    if not isinstance(entries, list) or not entries or len(entries) > 500:
        raise ValueError("shots 应为 1..500 项列表")
    seen = set()
    for s in entries:
        if not isinstance(s, dict) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,39}", str(s.get("id", ""))) or s["id"] in seen:
            raise ValueError("镜号需唯一且仅含字母、数字、下划线或横线")
        seen.add(s["id"])
        number(s.get("duration"), "duration", .25, 300)
        for key in ("visual_prompt", "subtitle"):
            if not isinstance(s.get(key), str):
                raise ValueError(key + " 必须为文本")
        if not s["visual_prompt"].strip():
            raise ValueError("visual_prompt 不能为空")
        if "-->" in s["subtitle"] or "\n\n" in s["subtitle"]:
            raise ValueError("字幕不可包含 SRT 控制分隔符")
    with project(path) as (root, state):
        brief = read(root / "brief.json")
        total = sum(s["duration"] for s in entries)
        if abs(total - brief["target_seconds"]) > brief["target_seconds"] * .1:
            raise ValueError("总时长需在简报目标 ±10% 内；先明确修改 brief.json 或镜头时长")
        old = {s["id"]: s for s in shots(root)}
        for k, a in state["assets"].items():
            sid = k.split(":")[0]
            if sid in old and old[sid] != next((s for s in entries if s["id"] == sid), None):
                a["stale"] = True
        write(root / "plan.json", data)
        invalidate(state)
        save(root, state)
        return {"shots": len(entries), "seconds": total, "next": "采用参考并生成/登记镜头素材"}


def asset(path, file, kind, shot=None, source="", rights=""):
    if kind not in KINDS or not source.strip() or not rights.strip():
        raise ValueError("需要有效 kind、source 来源和 rights 使用依据")
    src = Path(file).expanduser().resolve(strict=True)
    info = probe(src)
    streams = info.get("streams", [])
    expected = "video" if kind == "visual" else "audio"
    if not any(s["codec_type"] == expected for s in streams):
        raise ValueError("素材缺少 " + expected + " 流")
    with project(path) as (root, state):
        if kind != "music" and shot not in {s["id"] for s in shots(root)}:
            raise ValueError("镜号不存在")
        key = "global:music" if kind == "music" else shot + ":" + kind
        sha = digest(src)
        dest = root / "assets" / (sha + src.suffix.lower())
        if not dest.exists():
            shutil.copy2(src, dest)
        state["assets"][key] = {"path": str(dest.relative_to(root)), "sha256": sha, "source": source, "rights": rights,
                                 "duration": duration(info), "registered_at": now(), "stale": False}
        invalidate(state)
        save(root, state)
        return {"key": key, "path": str(dest), "sha256": sha}


def timestamp(seconds):
    ms = round(seconds * 1000)
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def render(path, burn_subtitles=None, music_gain=.15):
    number(music_gain, "music_gain", 0, 1)
    has_subtitles = bool(re.search(r"\bsubtitles\s+", command(["ffmpeg", "-hide_banner", "-filters"], 30)))
    if burn_subtitles is True and not has_subtitles:
        raise ValueError("当前 ffmpeg 缺少 subtitles/libass；安装完整构建，或传 burn_subtitles=false 输出旁挂 SRT")
    if burn_subtitles is None:
        burn_subtitles = has_subtitles
    with project(path) as (root, state):
        entries = shots(root)
        if not entries or missing(state, entries):
            raise ValueError("缺少计划或可采用的镜头画面")
        stale = [k for k, a in state["assets"].items() if a.get("stale") and (k == "global:music" or k.split(":")[0] in {s["id"] for s in entries})]
        if stale:
            raise ValueError("需重新采用过期素材: " + ", ".join(stale))
        for a in state["assets"].values():
            p = local(root, a["path"])
            if digest(p) != a["sha256"]:
                raise ValueError("素材已被外部修改，需重新登记: " + a["path"])
        brief = read(root / "brief.json")
        width, height, fps = brief["width"], brief["height"], brief["fps"]
        if not isinstance(fps, int) or not 1 <= fps <= 60:
            raise ValueError("fps 必须是 1..60 的整数")
        for v in (width, height):
            if not isinstance(v, int) or v < 64 or v > 4096 or v % 2:
                raise ValueError("画幅必须是 64..4096 的偶数整数")
        export_id = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:6]
        out = root / "exports" / export_id
        out.mkdir()
        try:
            with tempfile.TemporaryDirectory(prefix=".render-", dir=root) as work:
                work = Path(work)
                srt, elapsed = [], 0.0
                for idx, s in enumerate(entries):
                    a = state["assets"][s["id"] + ":visual"]
                    visual = local(root, a["path"])
                    is_image = visual.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".bmp")
                    sec = s["duration"]
                    if not is_image and a["duration"] + .08 < sec:
                        raise ValueError(s["id"] + " 视频短于镜头计划")
                    cmd = ["ffmpeg", "-v", "error", "-y"]
                    if is_image:
                        cmd += ["-loop", "1", "-framerate", str(fps)]
                    cmd += ["-i", str(visual)]
                    voice = state["assets"].get(s["id"] + ":voice")
                    if voice:
                        if voice["duration"] > sec + .08:
                            raise ValueError(s["id"] + " 配音超出镜头时长，请先修订")
                        cmd += ["-i", str(local(root, voice["path"]))]
                    else:
                        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
                    vf = "scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=%d" % (width, height, width, height, fps)
                    cmd += ["-map", "0:v:0", "-map", "1:a:0", "-vf", vf, "-af", "apad,aresample=48000", "-t", str(sec),
                            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ac", "2", str(work / ("%04d.mp4" % idx))]
                    command(cmd)
                    if s["subtitle"].strip():
                        srt.append("%d\n%s --> %s\n%s\n" % (len(srt) + 1, timestamp(elapsed), timestamp(elapsed + sec), s["subtitle"]))
                    elapsed += sec
                text = "\n".join(srt)
                (out / "subtitles.srt").write_text(text, encoding="utf-8")
                (work / "subtitles.srt").write_text(text, encoding="utf-8")
                (work / "concat.txt").write_text("\n".join("file '%04d.mp4'" % i for i in range(len(entries))), encoding="utf-8")
                command(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "concat.txt"), "-c", "copy", str(work / "joined.mp4")])
                cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(work / "joined.mp4")]
                music = state["assets"].get("global:music")
                if music:
                    cmd += ["-stream_loop", "-1", "-i", str(local(root, music["path"])), "-filter_complex",
                            "[1:a]volume=%s[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]" % music_gain, "-map", "0:v:0", "-map", "[a]"]
                else:
                    cmd += ["-map", "0:v:0", "-map", "0:a:0"]
                if burn_subtitles and text:
                    # Fixed relative filename avoids ffmpeg filter path interpolation.
                    cmd += ["-vf", "subtitles=subtitles.srt", "-c:v", "libx264", "-preset", "fast", "-crf", "20"]
                else:
                    cmd += ["-c:v", "copy"]
                cmd += ["-c:a", "aac", "-t", str(elapsed), "-movflags", "+faststart", str(out / "film.mp4")]
                result = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=1800)
                if result.returncode:
                    raise ValueError(result.stderr[-2500:])
            write(out / "manifest.json", {"at": now(), "brief": brief, "plan": read(root / "plan.json"), "assets": state["assets"],
                                          "burn_subtitles": burn_subtitles, "music_gain": music_gain, "engine_version": VERSION})
            invalidate(state)
            state["active_export"] = {"id": export_id, "path": str((out / "film.mp4").relative_to(root)), "sha256": digest(out / "film.mp4"),
                                       "manifest_sha256": digest(out / "manifest.json"), "subtitles_sha256": digest(out / "subtitles.srt"), "seconds": elapsed}
            save(root, state)
            return {"video": str(out / "film.mp4"), "subtitles": str(out / "subtitles.srt"), "stage": "review_pending",
                    "subtitles_burned": bool(burn_subtitles and text),
                    "note": "" if burn_subtitles else "字幕为旁挂 SRT；当前 MP4 未烧录字幕"}
        except Exception:
            write(out / "FAILED.json", {"at": now(), "note": "导出未完成；不作为当前成片"})
            raise


def active(root, state):
    exp = state.get("active_export")
    if not exp or digest(local(root, exp["path"])) != exp["sha256"]:
        raise ValueError("没有当前导出或导出文件已改变")
    folder = local(root, exp["path"]).parent
    if digest(folder / "manifest.json") != exp["manifest_sha256"]:
        raise ValueError("导出清单已改变")
    if digest(folder / "subtitles.srt") != exp["subtitles_sha256"]:
        raise ValueError("字幕已改变，请重新导出")
    manifest = read(folder / "manifest.json")
    if manifest["brief"] != read(root / "brief.json") or manifest["plan"] != read(root / "plan.json") or manifest["assets"] != state["assets"]:
        raise ValueError("项目已改变，请重新导出")
    for a in state["assets"].values():
        if digest(local(root, a["path"])) != a["sha256"]:
            raise ValueError("素材已改变，请重新登记并导出")
    return exp


def qa(path):
    with project(path) as (root, state):
        exp = active(root, state)
        video = local(root, exp["path"])
        info = probe(video)
        brief = read(root / "brief.json")
        vs = [s for s in info["streams"] if s["codec_type"] == "video"]
        aus = [s for s in info["streams"] if s["codec_type"] == "audio"]
        command(["ffmpeg", "-v", "error", "-xerror", "-i", str(video), "-f", "null", "-"])
        checks = {"decodable": True, "video": bool(vs), "audio_stream": bool(aus),
                  "dimensions": bool(vs) and vs[0]["width"] == brief["width"] and vs[0]["height"] == brief["height"],
                  "duration": abs(duration(info) - exp["seconds"]) < .25,
                  "srt_exists": (video.parent / "subtitles.srt").is_file()}
        state["qa"] = {"at": now(), "export_sha256": exp["sha256"], "passed": all(checks.values()), "checks": checks}
        save(root, state)
        write(video.parent / "qa.json", state["qa"])
        return state["qa"]


def review(path, data):
    if data.get("mode") not in ("self", "independent", "human") or not str(data.get("reviewer", "")).strip():
        raise ValueError("需提供 reviewer 与真实 mode")
    checks = data.get("checks", {})
    if set(checks) != set(CHECKS):
        raise ValueError("checks 必须包含 " + ", ".join(CHECKS))
    for v in checks.values():
        if not isinstance(v, dict) or v.get("result") not in ("pass", "fail", "not_run") or not str(v.get("evidence", "")).strip():
            raise ValueError("每项需 result 和 evidence")
    with project(path) as (root, state):
        exp = active(root, state)
        state["review"] = dict(data, at=now(), export_sha256=exp["sha256"])
        state["delivered_at"] = None
        save(root, state)
        write(local(root, exp["path"]).parent / "review.json", state["review"])
        return {"stage": stage(root, state), "content_passed": all(v["result"] == "pass" for v in checks.values())}


def deliver(path):
    with project(path) as (root, state):
        exp = active(root, state)
        q, r = state.get("qa"), state.get("review")
        if not q or not q["passed"] or q["export_sha256"] != exp["sha256"]:
            raise ValueError("当前版本尚未通过技术检查")
        if not r or r["export_sha256"] != exp["sha256"] or not all(v["result"] == "pass" for v in r["checks"].values()):
            raise ValueError("当前版本内容检查未完成或有失败项")
        state["delivered_at"] = now()
        save(root, state)
        return {"stage": "delivered", "video": str(local(root, exp["path"])), "review_mode": r["mode"]}


def usage(path, role, model, input_tokens=None, output_tokens=None, cost=None, currency=None):
    for n in (input_tokens, output_tokens):
        if n is not None and (not isinstance(n, int) or isinstance(n, bool) or n < 0):
            raise ValueError("token 数必须为非负整数或 null")
    if cost is not None:
        number(cost, "cost")
        if not currency:
            raise ValueError("记录成本时需指定币种")
    with project(path) as (root, state):
        entry = {"at": now(), "role": role, "model": model, "input_tokens": input_tokens, "output_tokens": output_tokens, "cost": cost, "currency": currency}
        state["usage"].append(entry)
        save(root, state)
        return entry


def http_json(url, token=None, data=None, key=None):
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if key:
        headers["Idempotency-Key"] = key
    body = None
    if data is not None:
        body = json.dumps(data, ensure_ascii=False, allow_nan=False).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.loads(response.read(2 * 1024 * 1024))


def provider(root, media_profile=None):
    if media_profile:
        import models
        cfg = models.load().get("media", {}).get(media_profile, {})
        if not cfg.get("enabled") or cfg.get("protocol") != "gateway":
            raise ValueError("所选媒体服务未配置异步网关")
        cfg = dict(cfg, currency=cfg.get("currency", "CNY"))
        token = models.key_for(cfg, "media:" + media_profile)
    else:
        cfg = read(root / "provider.json")
        token = os.environ.get(cfg.get("api_key_env", "STUDIO_PROVIDER_KEY"))
    url = cfg["base_url"].rstrip("/")
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" and not (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1")):
        raise ValueError("供应商需 HTTPS，本机测试可用 HTTP")
    return cfg, url, token


def submit(path, shot, kind, model, prompt, max_cost, approval, request_key, media_profile=None):
    number(max_cost, "max_cost", .000001)
    if not approval.strip() or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", request_key):
        raise ValueError("需要有效授权记录和稳定 request_key")
    with project(path) as (root, state):
        if request_key in state["jobs"]:
            existing = state["jobs"][request_key]
            if any(existing.get(k) != v for k, v in (("shot", shot), ("kind", kind), ("model", model), ("prompt", prompt))):
                raise ValueError("request_key 已被其他生成参数使用；不可复用到不同请求")
            return {k: v for k, v in dict(existing, note="已有任务，不重复提交；用 poll 对账").items() if k not in ("prompt", "approval")}
        cfg, url, token = provider(root, media_profile)
        brief = read(root / "brief.json")
        if state.get("blocked"):
            raise ValueError("项目存在待解决问题: " + state["blocked"])
        if cfg["currency"] != brief["currency"] or brief["budget"] is None:
            raise ValueError("需要已确定的同币种项目预算")
        reserved = sum(j["reserved_cost"] for j in state["jobs"].values() if j["status"] not in ("failed", "cancelled"))
        if reserved + max_cost > brief["budget"] + 1e-9:
            raise ValueError("超出项目预算")
        if kind not in KINDS or (kind != "music" and shot not in {s["id"] for s in shots(root)}):
            raise ValueError("kind 或 shot 无效")
        job = {"key": request_key, "shot": shot, "kind": kind, "model": model, "prompt": prompt, "reserved_cost": max_cost,
               "actual_cost": None, "approval": approval, "status": "submitting", "base_url": url, "at": now()}
        job["media_profile"] = media_profile
        job["shot_snapshot"] = next((s for s in shots(root) if s["id"] == shot), None) if kind != "music" else None
        state["jobs"][request_key] = job
        save(root, state)  # Reserve before network; uncertain responses never cause blind re-submit.
        try:
            response = http_json(url + "/jobs", token, {"kind": kind, "model": model, "prompt": prompt, "shot": shot,
                                 "max_cost": max_cost, "currency": brief["currency"], "request_key": request_key}, request_key)
            job["remote_id"] = str(response["id"])
            job["status"] = "queued"
        except Exception as e:
            job["status"] = "unknown"
            job["error"] = type(e).__name__ + ": " + str(e)[:200]
        save(root, state)
        return {k: v for k, v in job.items() if k != "prompt"}


def poll(path, request_key):
    with project(path) as (root, state):
        job = state["jobs"][request_key]
        cfg, url, token = provider(root, job.get("media_profile"))
        if url != job["base_url"]:
            raise ValueError("供应商已改变，不能跨服务对账")
        remote_id = job.get("remote_id")
        route = "/jobs/" + urllib.parse.quote(remote_id, safe="") if remote_id else "/jobs/by-key/" + urllib.parse.quote(request_key, safe="")
        response = http_json(url + route, token)
        st = response.get("status")
        if st not in ("queued", "running", "succeeded", "failed", "cancelled"):
            raise ValueError("未知供应商状态")
        job["status"] = st
        if response.get("id"):
            job["remote_id"] = str(response["id"])
        cost = response.get("actual_cost")
        if cost is not None:
            number(cost, "actual_cost")
            if response.get("currency") != cfg["currency"]:
                raise ValueError("返回币种与配置不一致")
            job["actual_cost"] = cost
            if cost > job["reserved_cost"]:
                job["reserved_cost"] = cost
                state["blocked"] = "供应商终费超过约定上限，需核账"
        # A failed job can still have partial charges; preserve these in budget accounting.
        if st in ("failed", "cancelled") and cost != 0:
            job["status"] = "cost_pending" if cost is None else "failed_charged"
            if cost is not None:
                job["reserved_cost"] = cost
        job["asset_url"] = response.get("asset_url")
        job["updated_at"] = now()
        save(root, state)
        return {k: v for k, v in job.items() if k not in ("prompt", "approval")}


def fetch(path, request_key, rights):
    # No credentials forwarded to asset hosts. A signed URL is supplied by the gateway.
    with project(path) as (root, state):
        job = state["jobs"][request_key].copy()
        if job["status"] != "succeeded" or not job.get("asset_url"):
            raise ValueError("任务尚未返回可下载成果")
        if job["kind"] != "music" and job.get("shot_snapshot") != next((s for s in shots(root) if s["id"] == job["shot"]), None):
            raise ValueError("生成期间镜头计划已改变，不能把旧成果自动采用到新镜头")
        url = job["asset_url"]
        u = urllib.parse.urlsplit(url)
        if u.scheme != "https" and not (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1")):
            raise ValueError("成果下载需要 HTTPS")
        suffix = Path(u.path).suffix.lower()
        if suffix not in (".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".wav", ".mp3", ".m4a", ".ogg"):
            suffix = ".mp4" if job["kind"] == "visual" else ".wav"
        dest = root / "jobs" / (request_key + suffix)
        temp = dest.with_suffix(suffix + ".part")
        try:
            with urllib.request.urlopen(url, timeout=30) as response, open(temp, "wb") as f:
                total = 0
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    total += len(chunk)
                    if total > 512 * 1024 * 1024:
                        raise ValueError("成果超过 512MiB 下载上限")
                    f.write(chunk)
            probe(temp)
            os.replace(temp, dest)
        finally:
            temp.unlink(missing_ok=True)
    return asset(path, str(dest), job["kind"], job["shot"], "provider-job:" + request_key, rights)


OPERATIONS = {f.__name__: f for f in (init, status, plan, asset, render, qa, review, deliver, usage, submit, poll, fetch)}


def role_run(path, role, prompt, approval="", files=None, max_tokens=None):
    import models
    return models.role_run(path, role, prompt, approval, files, max_tokens)


def media_generate(path, kind, prompt, approval, request_key, max_cost, shot=None, rights="用户确认可用于本项目", reference_files=None):
    import models
    return models.media_generate(path, kind, prompt, approval, request_key, max_cost, shot, rights, reference_files)


def media_poll(path, request_key):
    import models
    return models.media_poll(path, request_key)


OPERATIONS.update(role_run=role_run, media_generate=media_generate, media_poll=media_poll)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=OPERATIONS)
    parser.add_argument("--project", required=True)
    parser.add_argument("--args", default="{}", help="JSON 参数；大段输入使用 --args-file")
    parser.add_argument("--args-file", type=Path)
    ns = parser.parse_args()
    try:
        kwargs = read(ns.args_file) if ns.args_file else json.loads(ns.args)
        result = OPERATIONS[ns.operation](ns.project, **kwargs)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except Exception as e:
        print(json.dumps({"error": type(e).__name__, "message": str(e)}, ensure_ascii=False), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
