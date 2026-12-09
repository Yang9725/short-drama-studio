#!/usr/bin/env python3
"""Isolated adapter, instruction discovery and packaged CLI verification. No GUI claims."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
import install
sys.path.insert(0,str(BASE/"short-drama-studio/scripts"))
import mcp_server
import models

def main():
 with tempfile.TemporaryDirectory(prefix="drama-adapters-") as temp:
  root=Path(temp)
  for platform,adapter in install.ADAPTERS.items():
   user=root/platform
   if adapter['mode']=='merge':
    config=user/adapter['config']
    install.put(config,{'existing':'keep','mcpServers':{'other':{'command':'preserve'}}})
   result=install.install(platform,user_home=str(user))
   assert Path(result['skill']).joinpath('SKILL.md').is_file()
   overview=result['model_overview']
   assert all(r['execution']=='host' for r in overview['roles'].values())
   assert overview['user_guidance'] and overview['platform_media_tools']=='not_checked'
   assert set(overview['media'])=={'image','video','speech'}
   assert not (user/'.short-drama-studio/config.json').exists()
   assert not (user/'.short-drama-studio/setup-session.json').exists()
   if adapter['mode']=='merge':
    d=json.loads(Path(result['configuration']).read_text())
    assert d['existing']=='keep' and d['mcpServers']['other']['command']=='preserve'
    assert result['mcp_state']=='configured'
   else:assert result['configuration'] is None
   again=install.install(platform,user_home=str(user))
   if adapter['mode']=='merge':assert again['mcp_state']=='already_configured'
   if platform=='doubao':
    plugin=user/'.short-drama-studio/adapters/doubao/plugin'
    cli=json.loads((plugin/'com.doubao/cli.json').read_text())
    assert len(cli['connectors'])==1
    assert 'metadata:' in (plugin/'skills/short-drama-studio/SKILL.md').read_text()
  user=root/'legacy-codebuddy'
  legacy=user/'.codebuddy.json'
  install.put(legacy,{'mcpServers':{'existing':{'command':'keep'}}})
  result=install.install('codebuddy',user_home=str(user))
  assert result['configuration']==str(legacy.resolve())
  assert not (user/'.codebuddy/.mcp.json').exists()
  user=root/'jsonc';config=user/'.qwen/settings.json'
  config.parent.mkdir(parents=True);original='{// comment\n"mcpServers": {}}';config.write_text(original)
  try:install.install('qwen',user_home=str(user))
  except ValueError:pass
  else:raise AssertionError('JSONC must be preserved for host merge')
  assert config.read_text()==original
  user=root/'explicit'
  result=install.install('trae',user_home=str(user),mcp_config=str(user/'confirmed/mcp.json'))
  assert Path(result['configuration']).is_file()
  user=root/'preserved-models';settings=user/'.short-drama-studio'
  cfg=models.defaults();cfg['default_execution']='custom';cfg['default_profile']='own'
  cfg['profiles']={'own':{'model':'chosen-writer-model','base_url':'https://unused.example/v1'}}
  cfg['roles']['editor']['enabled']=False
  cfg['roles']['director']['execution']='host'
  cfg['media']={'image':{'enabled':True,'model':'chosen-image-model'}}
  install.put(settings/'config.json',cfg)
  install.put(settings/'secrets.json',{'profile:own':'fixture-secret-must-not-leak'})
  original=(settings/'config.json').read_bytes();original_keys=(settings/'secrets.json').read_bytes()
  result=install.install('generic',user_home=str(user));overview=result['model_overview']
  assert overview['roles']['writer']['model']=='chosen-writer-model'
  assert overview['roles']['director']['execution']=='host'
  assert not overview['roles']['editor']['enabled']
  assert overview['media']['image']['enabled'] and overview['platform_media_tools']=='not_checked'
  assert 'fixture-secret-must-not-leak' not in json.dumps(result)
  assert (settings/'config.json').read_bytes()==original and (settings/'secrets.json').read_bytes()==original_keys
  (settings/'config.json').write_text('{malformed')
  result=install.install('generic',user_home=str(user))
  assert 'error' in result['model_overview'] and 'roles' not in result['model_overview']
  assert (settings/'config.json').read_text()=='{malformed'
  guide=mcp_server.respond({'method':'tools/call','params':{'name':'studio_guide','arguments':{'stage':'overview'}}})
  assert '角色开关' in guide['content'][0]['text']
  assert mcp_server.respond({'method':'tools/call','params':{'name':'studio_guide','arguments':{'stage':'../../secret'}}})['isError']
  assert len(mcp_server.definitions())==18
  for args in (['version'],['guide','writer'],['models']):
   r=subprocess.run(['node',str(BASE/'bin/studio.cjs'),*args],env=dict(os.environ,SHORT_DRAMA_HOME=str(root/'settings')),capture_output=True,text=True)
   assert r.returncode==0,r.stderr
 print(json.dumps({'passed':True,'adapter_profiles':len(install.ADAPTERS),'client_ui_validation':'not_run','checks':['isolated installation and repeat installation','existing MCP preservation','explicit config override','Doubao plugin generation','MCP-only guide discovery and traversal rejection','Node CLI bridge','new-user guidance and preserved mixed routes without secrets, writes or invented media capabilities','unreadable model configuration reported without assuming defaults']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
