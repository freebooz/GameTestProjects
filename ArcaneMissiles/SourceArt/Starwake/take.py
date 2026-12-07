from client import *
import time
guard()
name,begin,end,width=sys.argv[1:]
dest=PROJECT/'Saved'/'StarwakeTakes'
dest.mkdir(exist_ok=True,parents=True)
request={'name':name,'start':int(begin),'end':int(end),'width':int(width),'height':int(width)*9//16}
(dest/'render_request.json').write_text(json.dumps(request))
editor_file('render.py')
job=dest/name/'job.json'
for _ in range(480):
    if job.exists():
        state=json.loads(job.read_text())
        if state.get('finished'):
            print(state,len(list(job.parent.glob('*.png'))))
            assert state.get('success')
            break
    time.sleep(1)
else:raise TimeoutError(name)
