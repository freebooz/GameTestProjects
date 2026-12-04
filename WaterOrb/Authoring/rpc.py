"""Run from the authoring workstation against the WaterOrb editor only."""
import json,sys,urllib.request,os
from pathlib import Path
here=Path(__file__).resolve().parent
def rpc(tool,**args):
    msg=dict(jsonrpc='2.0',id=1,method='tools/call',params=dict(name=tool,arguments=args))
    url='http://127.0.0.1:'+os.getenv('WATERORB_PORT','9413')+'/mcp'
    req=urllib.request.Request(url,json.dumps(msg).encode(),{'Content-Type':'application/json'})
    res=json.load(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=300))
    if 'error' in res:raise RuntimeError(res['error'])
    block=res['result'];v=block['content'][0]['text']
    if block.get('isError'):raise RuntimeError(v)
    try:return json.loads(v)
    except ValueError:return v
def check():
    status=rpc('monolith_status')
    assert status['project_name']=='WaterOrb',status['project_name']
    return status['project_name']
def script(command):
    out=rpc('editor_query',action='run_python',params=dict(command=command,unattended=True))
    for line in out.get('output',[]):print(line['output'].strip(),flush=True)
    if not out.get('success'):raise RuntimeError(out.get('result',out))
def ni(action,**params):
    out=rpc('niagara_query',action=action,params=params)
    if isinstance(out,dict) and (out.get('success') is False or out.get('error') or out.get('ok') is False):raise RuntimeError((action,out))
    return out
if __name__=='__main__':
    print(check())
    for f in sys.argv[1:]:script((here/f).as_posix())
