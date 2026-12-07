import json
import sys
import urllib.request
from pathlib import Path

import os
PORT = int(os.environ.get('DRAGON_UE_PORT', '9371'))
ROOT = "/Game/ArcaneMissiles/Starwake"
FOLDER = Path(__file__).resolve().parent
PROJECT = next(x for x in FOLDER.parents if (x / "ArcaneMissiles.uproject").is_file())
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def invoke(tool, args):
    data = {"jsonrpc":"2.0", "id":1, "method":"tools/call", "params":{"name":tool, "arguments":args}}
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/mcp", data=json.dumps(data).encode(), headers={"Content-Type":"application/json"})
    with opener.open(req, timeout=180) as res:
        body = json.load(res)
    if "error" in body:
        raise RuntimeError(body["error"])
    result = body["result"]
    if result.get("isError"):
        raise RuntimeError(result["content"][0]["text"])
    value = result["content"][0].get("text","")
    try: return json.loads(value)
    except ValueError: return value

def guard():
    s=invoke("monolith_status",{})
    if s.get("project_name") != "ArcaneMissiles" or s.get("server_port") != PORT:
        raise RuntimeError(f"Unexpected editor: {s.get('project_name')}")

def call(domain, action, **params):
    return invoke(domain+"_query", {"action":action, "params":params})

def ni(action, asset, **params):
    return call("niagara",action, asset_path=asset, **params)

def editor_file(name):
    r=call("editor","run_python",command=str(FOLDER / name),unattended=True)
    print(json.dumps(r,ensure_ascii=True))
    if isinstance(r,dict) and (r.get("success") is False or 'Traceback (most recent call last)' in str(r)):
        raise RuntimeError(name)

if __name__=="__main__":
    guard()
    if len(sys.argv)>2 and sys.argv[1]=="ue":
        editor_file(sys.argv[2])
    elif len(sys.argv)>1 and sys.argv[1]=="status":
        print(invoke("monolith_status",{}))
    else:
        params=json.load(sys.stdin)
        print(json.dumps(call(params["domain"],params["action"],**params.get("params",{})),ensure_ascii=True,indent=1))
