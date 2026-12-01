"""Scan GH Archive hourly files (free, data.gharchive.org) for explicit agent markers.

Output per hour: JSONL of marker hits in old repos (repo id < cutoff) plus a
sample of old repos with merged-PR events (control pool candidates).
"""
import gzip, json, re, sys, os, urllib.request, random

OLD_ID_MAX = 865_955_556  # 5th pct of repo ids created 2024-10-01 12:00 UTC (CreateEvent calibration)
MARKERS = {
    'claude': re.compile(r'co-authored-by:\s*claude|noreply@anthropic\.com|generated with \[?claude code', re.I),
    'cursor': re.compile(r'cursoragent@cursor\.com|co-authored-by:\s*cursor', re.I),
    'codex': re.compile(r'co-authored-by:\s*codex', re.I),
    'aider': re.compile(r'co-authored-by:\s*aider|^aider:', re.I | re.M),
    'copilot_trailer': re.compile(r'co-authored-by:\s*copilot', re.I),
}
BOT_PR = {'Copilot': 'copilot_swe', 'copilot-swe-agent[bot]': 'copilot_swe', 'google-labs-jules[bot]': 'jules',
          'devin-ai-integration[bot]': 'devin', 'cursor[bot]': 'cursor_bot'}
QUICK = [b'laude', b'anthropic', b'ursor', b'odex', b'aider', b'opilot', b'jules', b'devin']

def scan(hour, outdir):
    out = os.path.join(outdir, f'{hour}.jsonl')
    if os.path.exists(out):
        return
    url = f'https://data.gharchive.org/{hour}.json.gz'
    tmp = f'/tmp/gharchive/scan_{hour}.gz'
    import subprocess; subprocess.run(["curl", "-sfL", "-o", tmp, url], check=True)
    hits = []
    merged = {}
    for line in gzip.open(tmp):
        if b'"PushEvent"' in line[:200] or b'"type":"PushEvent"' in line:
            if not any(q in line for q in QUICK):
                continue
            e = json.loads(line)
            if e['type'] != 'PushEvent' or e['repo']['id'] >= OLD_ID_MAX:
                continue
            for c in e['payload'].get('commits') or []:
                msg = c.get('message', '') + '\n' + (c.get('author') or {}).get('email', '')
                for k, rx in MARKERS.items():
                    if rx.search(msg):
                        hits.append({'h': hour, 'kind': 'commit', 'm': k, 'repo': e['repo']['name'], 'rid': e['repo']['id'],
                                     'actor': e['actor']['login'], 'sha': c.get('sha')})
                        break
        elif b'"PullRequestEvent"' in line:
            e = json.loads(line)
            if e['type'] != 'PullRequestEvent' or e['repo']['id'] >= OLD_ID_MAX:
                continue
            p = e['payload']
            pr = p.get('pull_request') or {}
            user = (pr.get('user') or {}).get('login') or ''
            if user in BOT_PR and p.get('action') == 'opened':
                hits.append({'h': hour, 'kind': 'botpr', 'm': BOT_PR[user], 'repo': e['repo']['name'], 'rid': e['repo']['id'], 'actor': user})
            if p.get('action') == 'closed' and pr.get('merged'):
                merged.setdefault(e['repo']['name'], [e['repo']['id'], set()])[1].add(user)
    with open(out + '.tmp', 'w') as f:
        for h in hits:
            f.write(json.dumps(h) + '\n')
        for name, (rid, users) in merged.items():
            f.write(json.dumps({'h': hour, 'kind': 'merged', 'repo': name, 'rid': rid, 'n_users': len(users)}) + '\n')
    os.rename(out + '.tmp', out)
    os.remove(tmp)

if __name__ == '__main__':
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    for hour in sys.argv[2:]:
        try:
            scan(hour, outdir)
            print('done', hour, flush=True)
        except Exception as ex:
            print('fail', hour, ex, flush=True)
