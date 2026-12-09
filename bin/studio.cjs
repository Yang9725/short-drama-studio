#!/usr/bin/env node
'use strict';
const {spawnSync}=require('node:child_process');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const candidates=process.env.SHORT_DRAMA_PYTHON ? [[process.env.SHORT_DRAMA_PYTHON]] : (process.platform==='win32' ? [['py','-3'],['python'],['python3']] : [['python3'],['python']]);
const python=candidates.find(c=>spawnSync(c[0],[...c.slice(1),'-c','import sys;sys.exit(sys.version_info<(3,9))'],{stdio:'ignore'}).status===0);
const [op,...args]=process.argv.slice(2);
if(op==='version'||op==='--version'){console.log(require('../package.json').version);process.exit(0)}
if(!op||op==='--help'){console.log('short-drama-studio version | setup [--reopen] | models | guide [stage] | install [installer options] | mcp | <operation> --project <path> --args <JSON>');process.exit(0)}
if(!python){console.error('需要 Python 3.9+；可设置 SHORT_DRAMA_PYTHON 为可用解释器路径。');process.exit(1)}
let script,more=[];
const scripts=path.join(root,'short-drama-studio','scripts');
if(op==='install'){script=path.join(root,'install.py');more=args.length?args:['--platform','generic'];}
else if(op==='setup'){script=path.join(scripts,'setup_ui.py');more=['--open',...args];}
else if(op==='mcp'){script=path.join(scripts,'mcp_server.py');}
else if(op==='models'||op==='guide'){script=path.join(root,'adapters','cli.py');more=[op,...args];}
else {script=path.join(scripts,'studio.py');more=[op,...args];}
const r=spawnSync(python[0],[...python.slice(1),script,...more],{stdio:'inherit'});
if(r.error)console.error(r.error.message);
process.exit(r.status===null?1:r.status);
