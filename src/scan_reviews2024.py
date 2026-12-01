"""Review intensity in the pre-period (Feb 2024 - Jan 2025, same sampled hours as the frame), from GH Archive:
per repo, merged PRs and PR reviews written by someone other than the PR author. Ratio = reviews per merged PR.
Replaces most of the slow search-API moderator (see CHANGELOG)."""
import gzip, json, sys, os, subprocess
OLD_ID_MAX = 865_955_556
def scan(hour, outdir):
    out = os.path.join(outdir, f'{hour}.json')
    if os.path.exists(out):
        return
    tmp = f'/tmp/gharchive/rev_{hour}.gz'
    subprocess.run(['curl', '-sfL', '-o', tmp, f'https://data.gharchive.org/{hour}.json.gz'], check=True)
    rec = {}
    for line in gzip.open(tmp):
        head = line[:300]
        isrev = b'PullRequestReviewEvent' in head
        if not isrev and b'"PullRequestEvent"' not in head:
            continue
        e = json.loads(line)
        if e['repo']['id'] >= OLD_ID_MAX:
            continue
        p = e['payload']; pr = p.get('pull_request') or {}
        au = (pr.get('user') or {}).get('login') or ''
        r = rec.setdefault(e['repo']['name'], [0, 0, []])
        if e['type'] == 'PullRequestEvent' and p.get('action') == 'closed' and pr.get('merged') and not au.endswith('[bot]'):
            r[0] += 1
        elif e['type'] == 'PullRequestReviewEvent':
            rv = ((p.get('review') or {}).get('user') or {}).get('login') or e['actor']['login']
            if rv and rv != au and not rv.endswith('[bot]'):
                r[1] += 1
                if rv not in r[2]:
                    r[2].append(rv)
    rec = {k: v for k, v in rec.items() if v[0] or v[1]}
    json.dump(rec, open(out + '.tmp', 'w')); os.rename(out + '.tmp', out); os.remove(tmp)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for h in sys.argv[2:]:
        try:
            scan(h, sys.argv[1]); print('done', h, flush=True)
        except Exception as ex:
            print('fail', h, ex, flush=True)
