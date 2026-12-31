import json
from pathlib import Path
from skyline import skyline
root=Path(__file__).resolve().parent
folder=root/'artifacts'
folder.mkdir(parents=True,exist_ok=True)
get=lambda f:(root/f).read_text(encoding='utf-8')
ps=json.loads(get('records.json'))
assert len(set(p['id'] for p in ps))==len(ps)
for p in ps:
    assert p['url'].startswith('https://') and 'gov.cn/' in p['url']
text=get('page.html')
for key,val in [('style',get('design.css')),('scene',skyline()),('script',get('app.js')),('records',json.dumps(ps,ensure_ascii=False).replace('<',r'\u003c'))]:
    text=text.replace('%%%'+key+'%%%',val)
(folder/'秦策·西安企业政策顾问.html').write_text(text,encoding='utf-8')
print(len(ps),len(text))
