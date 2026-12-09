"""Small command bridge shared by desktop CLI connectors."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"short-drama-studio/scripts"))
import models
if sys.argv[1]=="models":
    print(json.dumps({"default_execution":models.load()["default_execution"],"roles":models.routes(),"media":{k:{"enabled":p.get("enabled",False),"model":p.get("model")} for k,p in models.load().get("media",{}).items()}},ensure_ascii=False))
else:
    from mcp_server import guide
    print(json.dumps(guide(sys.argv[2] if len(sys.argv)>2 else "overview"),ensure_ascii=False))
