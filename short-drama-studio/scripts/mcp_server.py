#!/usr/bin/env python3
"""Minimal stdio MCP adapter. No third-party dependencies; stdout is JSON-RPC only."""
import inspect
import json
import os
from pathlib import Path
import sys
import studio

ROOT = Path(os.environ.get("STUDIO_PROJECTS_ROOT", "~/short-drama-projects")).expanduser().resolve()
DESCRIPTIONS = {
    "init": "创建短剧项目，保存需求与暂定规格。不会调用收费模型。",
    "status": "读取当前阶段、缺失镜头、成本与实际 token 摘要。",
    "plan": "校验并保存镜头计划；修改使旧导出失效。",
    "asset": "复制并登记已采用媒体，需明确来源与使用依据。",
    "render": "同步合成 MP4/SRT；需 ffmpeg，长片优先 CLI 避免客户端超时。",
    "qa": "完整解码和技术检查，不代表内容验收。",
    "review": "记录真实观看/听审结果，不能虚构感知证据。",
    "deliver": "仅当前版本技术与内容检查均通过后标记交付。",
    "usage": "登记宿主报告的实际 token 和成本，未知传 null。",
    "submit": "向已配置生成网关提交收费任务，预算和有效授权必需，幂等键防重复提交。",
    "poll": "查询一次生成状态并对账，不自动循环轮询。",
    "fetch": "下载已完成生成成果并登记；需提供素材使用依据。",
    "role_run": "执行角色路由：默认返回任务供当前平台模型完成；自定义模式按已配 API 调用并需授权。host 返回 awaiting_host 不是成品。",
    "media_generate": "通过用户配置的图像、配音或视频网关生成素材；需预算、授权和请求键。",
    "media_poll": "查询一次用户配置的视频生成任务；支持方舟或兼容异步网关，不自动循环轮询。",
}
TYPES = {"seconds": "number", "width": "integer", "height": "integer", "budget": "number", "data": "object",
         "burn_subtitles": "boolean", "music_gain": "number", "input_tokens": "integer", "output_tokens": "integer",
         "cost": "number", "max_cost": "number", "files": "array", "reference_files": "array", "max_tokens": "integer"}


GUIDES = {"overview": "SKILL.md", **{k: "references/"+k+".md" for k in ("producer","writer","director","art","sound","editor","reviewer","roles","models","tools")}}


def guide(stage="overview"):
    if stage not in GUIDES:
        raise ValueError("未知阶段；请选择 "+", ".join(GUIDES))
    return {"stage":stage,"projects_root":str(ROOT),"instructions":(Path(__file__).resolve().parents[1]/GUIDES[stage]).read_text(encoding="utf-8")}


def definitions():
    result = []
    for name, fn in studio.OPERATIONS.items():
        props = {"path": {"type": "string", "description": "绝对项目路径，必须位于 STUDIO_PROJECTS_ROOT 下"}}
        required = ["path"]
        for key, p in inspect.signature(fn).parameters.items():
            if key == "path":
                continue
            t = TYPES.get(key, "string")
            props[key] = {"type": [t, "null"] if p.default is None else t}
            if key == "kind":
                props[key]["enum"] = ["image", "video", "speech"] if name == "media_generate" else list(studio.KINDS)
            if key in ("files", "reference_files"):
                props[key]["items"] = {"type": "string"}
            if p.default is inspect.Parameter.empty:
                required.append(key)
        result.append({"name": "studio_" + name, "description": DESCRIPTIONS[name],
                       "inputSchema": {"type": "object", "properties": props, "required": required, "additionalProperties": False}})
    result += [
        {"name":"studio_guide","description":"按需读取工作室方法；仅有 MCP 的客户端先读 overview，再读当前阶段。",
         "inputSchema":{"type":"object","properties":{"stage":{"type":"string","enum":list(GUIDES)}},"additionalProperties":False}},
        {"name": "studio_setup", "description": "打开本机模型设置页；密钥应由用户直接填入页面，不通过聊天收集。",
         "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
        {"name": "studio_models", "description": "查看八角色模型分配和媒体配置状态，不返回密钥。",
         "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
    ]
    return result


def respond(req):
    method, params = req.get("method"), req.get("params", {})
    if method == "initialize":
        requested = params.get("protocolVersion")
        return {"protocolVersion": requested if requested in ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25") else "2025-11-25",
                "capabilities": {"tools": {"listChanged": False}}, "serverInfo": {"name": "short-drama-studio", "version": studio.VERSION},
                "instructions":"短剧制作先调用 studio_guide(stage=overview)，按用户交付范围和角色开关推进。默认由当前会话模型完成文字角色，无需额外密钥。自定义模型可选，已有自定义路由继续保留；host 任务交接需由你实际完成。"}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": definitions()}
    if method == "tools/call":
        try:
            name = params["name"]
            if name == "studio_guide":
                result=guide(**params.get("arguments",{}))
                return {"content":[{"type":"text","text":json.dumps(result,ensure_ascii=False)}]}
            if name == "studio_setup":
                import setup_ui
                result = setup_ui.launch()
                return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}
            if name == "studio_models":
                import models
                result = {"default_execution": models.load()["default_execution"], "roles": models.routes(), "media": {k: {"enabled": p.get("enabled", False), "model": p.get("model")} for k, p in models.load().get("media", {}).items()},
                          "note": "host 使用当前会话模型，不需要额外 API 配置；MCP 不读取宿主密钥，也不保证宿主媒体能力。宿主模型名称和用量未提供时保持未知。"}
                return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}
            if not name.startswith("studio_") or name[7:] not in studio.OPERATIONS:
                raise ValueError("未知工具")
            args = dict(params.get("arguments", {}))
            target = Path(args.pop("path")).expanduser().resolve()
            if target == ROOT or not target.is_relative_to(ROOT):
                raise ValueError("项目路径必须在 STUDIO_PROJECTS_ROOT 的子目录")
            result = studio.OPERATIONS[name[7:]](str(target), **args)
            return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}], "isError": False}
        except Exception as e:
            return {"content": [{"type": "text", "text": json.dumps({"error": type(e).__name__, "message": str(e)}, ensure_ascii=False)}], "isError": True}
    raise KeyError("未知方法")


def main():
    for line in sys.stdin:
        req = None
        try:
            req = json.loads(line)
            if not isinstance(req, dict) or req.get("jsonrpc") != "2.0":
                raise ValueError("无效 JSON-RPC 请求")
            if "id" not in req:
                continue
            result = respond(req)
            message = {"jsonrpc": "2.0", "id": req["id"], "result": result}
        except Exception as e:
            message = {"jsonrpc": "2.0", "id": req.get("id") if isinstance(req, dict) else None,
                       "error": {"code": -32601 if isinstance(e, KeyError) else -32600, "message": str(e)}}
        print(json.dumps(message, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
