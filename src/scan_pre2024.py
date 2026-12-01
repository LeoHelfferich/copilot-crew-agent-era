"""Pre-period activity scan (2024 GH Archive hours): per old repo, merged-PR authors per hour.
Used (a) to prefilter candidates on PRE-treatment activity only and (b) as the never-marked control pool."""
import gzip, json, sys, os, subprocess
OLD_ID_MAX = 865_955_556
def scan(hour, outdir):
    out = os.path.join(outdir, f'{hour}.json')
    if os.path.exists(out):
        return
    tmp = f'/tmp/gharchive/pre_{hour}.gz'
    subprocess.run(['curl', '-sfL', '-o', tmp, f'https://data.gharchive.org/{hour}.json.gz'], check=True)
    rec = {}
    for line in gzip.open(tmp):
        if b'"PullRequestEvent"' not in line[:300] and b'"type":"PullRequestEvent"' not in line:
            continue
        e = json.loads(line)
        if e['type'] != 'PullRequestEvent' or e['repo']['id'] >= OLD_ID_MAX:
            continue
        p = e['payload']; pr = p.get('pull_request') or {}
        if p.get('action') == 'closed' and pr.get('merged'):
            u = (pr.get('user') or {}).get('login') or ''
            if u.endswith('[bot]'):
                continue
            rec.setdefault(e['repo']['name'], set()).add(u)
    json.dump({k: sorted(v) for k, v in rec.items()}, open(out + '.tmp', 'w'))
    os.rename(out + '.tmp', out); os.remove(tmp)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for h in sys.argv[2:]:
        try:
            scan(h, sys.argv[1]); print('done', h, flush=True)
        except Exception as ex:
            print('fail', h, ex, flush=True)
