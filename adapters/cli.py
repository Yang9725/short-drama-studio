"""Small command bridge shared by desktop CLI connectors."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"short-drama-studio/scripts"))
import models
if sys.argv[1]=="models":
    print(json.dumps(models.overview(),ensure_ascii=False))
else:
    from mcp_server import guide
    print(json.dumps(guide(sys.argv[2] if len(sys.argv)>2 else "overview"),ensure_ascii=False))
