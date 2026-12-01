"""Pre-period review density via unauthenticated GitHub search (10 req/min): share of merged PRs in the
12 months before g that have an approving review (`review:approved`). Public metadata only; no token."""
import json, sys, os, time, urllib.parse, subprocess
sys.path.insert(0, 'src')
from sample import madd

def count(q):
    url = 'https://api.github.com/search/issues?per_page=1&q=' + urllib.parse.quote(q)
    for attempt in range(5):
        r = subprocess.run(['curl', '-s', '-H', 'Accept: application/vnd.github+json', url], capture_output=True, text=True)
        body = r.stdout
        try:
            d = json.loads(body)
        except Exception:
            d = {}
        if 'total_count' in d:
            return d['total_count'], d.get('incomplete_results')
        time.sleep(65)
    return None, None

def main(sample_file, out):
    S = json.load(open(sample_file))['units']
    res = json.load(open(out)) if os.path.exists(out) else {}
    from frame import load_frame
    import random
    FR, _ = load_frame()
    todo = [u for u in S if u['arm'] == 'trailer' and u['repo'] in FR and u['repo'] not in res]
    random.Random(20261123).shuffle(todo)  # random subset if we run out of time; order is seeded
    for u in todo:
        g = u['g']; a, b = madd(g, -12) + '-01', madd(g, -1) + '-28'
        base = f'repo:{u["repo"]} is:pr is:merged merged:{a}..{b}'
        n, inc1 = count(base); time.sleep(6.5)
        k, inc2 = count(base + ' review:approved'); time.sleep(6.5)
        res[u['repo']] = {'merged': n, 'approved': k, 'incomplete': bool(inc1 or inc2)}
        json.dump(res, open(out, 'w'), indent=0)
        print(u['repo'], n, k, flush=True)

if __name__ == '__main__':
    main('data/derived/sample.json', 'data/derived/review_density.json')
