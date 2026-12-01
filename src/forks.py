"""Fork check for eligible units via the public github.com repo page (no API quota)."""
import json, subprocess, time, re, os, sys
sys.path.insert(0, 'src')
from frame import load_frame
S = json.load(open('data/derived/sample.json'))['units']
FR, _ = load_frame()
out = 'data/derived/fork_check.json'
res = json.load(open(out)) if os.path.exists(out) else {}
todo = [u['repo'] for u in S if u['repo'] in FR and u['repo'] not in res]
for r in todo:
    p = subprocess.run(['curl', '-sL', '-A', 'Mozilla/5.0 (research; public page check)', f'https://github.com/{r}'],
                       capture_output=True, text=True, errors='replace')
    h = p.stdout
    if '"isFork":true' in h:
        res[r] = {'fork': True}
    elif len(h) < 5000:
        res[r] = {'fork': None, 'len': len(h)}
    elif '"isFork":false' in h:
        res[r] = {'fork': False}
    else:
        res[r] = {'fork': None, 'len': len(h)}
    json.dump(res, open(out, 'w'))
    time.sleep(1.2)
json.dump(sorted(r for r, v in res.items() if v.get('fork')), open('data/derived/forks.json', 'w'))
print(len(res), sum(1 for v in res.values() if v.get('fork')), sum(1 for v in res.values() if v.get('fork') is None))
