"""Build a monthly repo panel from a commits-only clone (no GitHub API needed).

clone: git clone --bare --filter=tree:0 --no-tags --shallow-since=2022-09-01
Outputs one JSON per repo with monthly counts and treatment info.
"""
import hashlib, subprocess, re, json, os, sys, collections, datetime as dt

CLONE_DIR = os.environ.get('CLONE_DIR', os.path.join('..', 'crew-clones'))  # outside repo; rebuildable
SINCE = '2023-06-01'
TRAILER = {
    'claude': re.compile(r'co-authored-by:\s*claude|noreply@anthropic\.com|generated with \[?claude code', re.I),
    'cursor': re.compile(r'cursoragent@cursor\.com|co-authored-by:\s*cursor\b', re.I),
    'codex': re.compile(r'co-authored-by:\s*codex', re.I),
    'aider': re.compile(r'co-authored-by:\s*aider|^aider:', re.I | re.M),
    'copilot_trailer': re.compile(r'co-authored-by:\s*copilot\b', re.I),
}
LAUNCH = {'claude': '2025-02', 'cursor': '2025-05', 'codex': '2025-05', 'aider': '2023-06', 'copilot_trailer': '2025-02'}
BOT_AUTHOR = {
    'copilot_swe': re.compile(r'^(copilot|copilot-swe-agent(\[bot\])?)$|198982749\+copilot@users\.noreply', re.I),
    'jules': re.compile(r'google-labs-jules', re.I),
    'devin': re.compile(r'devin-ai-integration', re.I),
    'cursor_bot': re.compile(r'^cursor(\[bot\])?$|cursoragent', re.I),
}
BOT_LAUNCH = {'copilot_swe': '2025-05', 'jules': '2025-05', 'devin': '2024-03', 'cursor_bot': '2025-05'}
NONHUMAN = re.compile(r'\[bot\]|-bot\b|\bbot@|github-actions|dependabot|renovate|noreply@anthropic|^claude$|cursoragent|'
                      r'copilot|jules|devin-ai|semantic-release|greenkeeper|snyk|mergify|allcontributors|pre-commit-ci|'
                      r'imgbot|codecov|weblate|transifex|crowdin|action@github|noreply@github\.com$', re.I)
PR_MERGE = re.compile(r'^Merge pull request #(\d+) from (\S+)')
PR_SQUASH = re.compile(r'\(#(\d+)\)\s*$')
REVERT = re.compile(r'^Revert ["\']', re.I)
CO_AUTHOR = re.compile(r'co-authored-by:\s*([^<\n]*?)\s*<([^>]+)>', re.I)
SEP, END = '\x1f', '\x1e'

def run(cmd, cwd=None, timeout=900):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=timeout, text=True, errors='replace')

def clone(full):
    path = os.path.join(CLONE_DIR, full.replace('/', '__') + '.git')
    if os.path.exists(os.path.join(path, 'HEAD')):
        return path, None
    os.makedirs(CLONE_DIR, exist_ok=True)
    r = run(['git', 'clone', '--bare', '--quiet', '--filter=tree:0', '--no-tags', f'--shallow-since={SINCE}',
             f'https://github.com/{full}.git', path], timeout=1200)
    if r.returncode != 0:
        run(['rm', '-rf', path])
        return None, r.stderr.strip()[-300:]
    return path, None

def ident(email, name):
    """Pseudonymous id: no e-mails or names are stored (privacy rule)."""
    e = (email or '').lower().strip()
    m = re.match(r'^(\d+\+)?([^@]+)@users\.noreply\.github\.com$', e)
    raw = m.group(2) if m else (e or (name or '').lower())
    return hashlib.sha1(('crew-salt|' + raw).encode()).hexdigest()[:12]

def month(ts):
    return dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).strftime('%Y-%m')

def build(full):
    path, err = clone(full)
    if not path:
        return {'repo': full, 'error': 'clone: ' + (err or '')}
    fmt = SEP.join(['%H', '%P', '%ae', '%an', '%ct', '%s', '%b']) + END
    r = run(['git', 'log', 'HEAD', f'--format={fmt}'], cwd=path)
    if r.returncode != 0:
        return {'repo': full, 'error': 'log: ' + r.stderr[-300:]}
    commits = {}
    order = []
    for rec in r.stdout.split(END):
        rec = rec.strip('\n')
        if not rec:
            continue
        p = rec.split(SEP)
        if len(p) < 7:
            continue
        h, parents, ae, an, ct, s, b = p[:7]
        commits[h] = (parents.split(), ae, an, ct, s, b)
        order.append(h)
    r2 = run(['git', 'rev-list', '--first-parent', 'HEAD'], cwd=path)
    fp = r2.stdout.split()
    humans = collections.defaultdict(set)      # month -> idents
    commits_m = collections.Counter()
    trailer_m = collections.defaultdict(lambda: collections.Counter())  # month -> marker -> count
    trailer_authors = collections.defaultdict(set)  # (marker) -> set of (month, ident)
    first_marker = {}
    for h in order:
        parents, ae, an, ct, s, b = commits[h]
        m = month(ct)
        if m < SINCE[:7]:
            continue
        idn = ident(ae, an)
        human = not NONHUMAN.search(ae or '') and not NONHUMAN.search(an or '')
        msg = s + '\n' + b + '\n' + (ae or '')
        for k, rx in TRAILER.items():
            if rx.search(msg) and m >= LAUNCH[k]:
                trailer_m[m][k] += 1
                who = idn if human else None
                if not human:  # agent-authored commit: take first human co-author as the adopter
                    for cn, ce in CO_AUTHOR.findall(b):
                        if not NONHUMAN.search(ce) and not NONHUMAN.search(cn):
                            who = ident(ce, cn)
                            break
                if who:
                    trailer_authors[k].add((m, who))
                if k not in first_marker or ct < first_marker[k][0]:
                    first_marker[k] = (ct, who, h[:10])
        for k, rx in BOT_AUTHOR.items():
            if (rx.search(an or '') or rx.search(ae or '')) and m >= BOT_LAUNCH[k]:
                trailer_m[m]['bot_' + k] += 1
                if 'bot_' + k not in first_marker or ct < first_marker['bot_' + k][0]:
                    first_marker['bot_' + k] = (ct, None, h[:10])
        if human and len(parents) <= 1:
            humans[m].add(idn)
            commits_m[m] += 1
    prs = collections.defaultdict(dict)  # month -> pr# -> author ident
    reverts = collections.Counter()
    mergec, merged_by_other = collections.Counter(), collections.Counter()
    fp_total = collections.Counter()
    for h in fp:
        if h not in commits:
            continue
        parents, ae, an, ct, s, b = commits[h]
        m = month(ct)
        if m < SINCE[:7]:
            continue
        fp_total[m] += 1
        if REVERT.search(s):
            reverts[m] += 1
        mm = PR_MERGE.match(s)
        if mm and len(parents) >= 2:
            p2 = commits.get(parents[1])
            au = ident(p2[1], p2[2]) if p2 else None
            botp = p2 and (NONHUMAN.search(p2[1] or '') or NONHUMAN.search(p2[2] or ''))
            prs[m][mm.group(1)] = (au, bool(botp))
            merger = ident(ae, an)
            mergec[m] += 1
            if au and merger != au:
                merged_by_other[m] += 1
            continue
        ms = PR_SQUASH.search(s)
        if ms:
            botp = NONHUMAN.search(ae or '') or NONHUMAN.search(an or '')
            prs[m][ms.group(1)] = (ident(ae, an), bool(botp))
    months = sorted(set(humans) | set(prs) | set(trailer_m))
    panel = {}
    for m in months:
        pm = prs.get(m, {})
        panel[m] = {
            'prs': len(pm), 'prs_human': sum(1 for a, bt in pm.values() if not bt),
            'pr_authors': sorted({a for a, bt in pm.values() if a and not bt}),
            'pr_by': collections.Counter(a for a, bt in pm.values() if a and not bt),
            'humans': len(humans.get(m, ())), 'human_ids': sorted(humans.get(m, ())),
            'commits': commits_m.get(m, 0), 'reverts': reverts.get(m, 0),
            'markers': dict(trailer_m.get(m, {})),
            'fp_commits': fp_total.get(m, 0), 'merge_commits': mergec.get(m, 0),
            'merged_by_other': merged_by_other.get(m, 0),
        }
    first = {k: {'month': month(v[0]), 'author': v[1], 'sha': v[2]} for k, v in first_marker.items()}
    trailer_people = {k: sorted(v) for k, v in trailer_authors.items()}
    oldest = min((commits[h][3] for h in order), default=None)
    return {'repo': full, 'n_commits': len(order), 'oldest_in_clone': month(oldest) if oldest else None,
            'first': first, 'trailer_people': trailer_people, 'panel': panel,
            'shallow': os.path.exists(os.path.join(path, 'shallow'))}

if __name__ == '__main__':
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    for full in sys.argv[2:]:
        out = os.path.join(outdir, full.replace('/', '__') + '.json')
        if os.path.exists(out):
            continue
        try:
            res = build(full)
        except Exception as ex:
            res = {'repo': full, 'error': repr(ex)[:300]}
        json.dump(res, open(out, 'w'), default=lambda o: dict(o) if isinstance(o, collections.Counter) else str(o))
        print(full, res.get('error', 'ok'), flush=True)

def build_and_clean(full, outdir):
    """Build panel JSON, then delete the clone (disk budget)."""
    out = os.path.join(outdir, full.replace('/', '__') + '.json')
    if os.path.exists(out):
        return
    try:
        res = build(full)
    except Exception as ex:
        res = {'repo': full, 'error': repr(ex)[:300]}
    json.dump(res, open(out + '.tmp', 'w'), default=lambda o: dict(o) if isinstance(o, collections.Counter) else str(o))
    os.rename(out + '.tmp', out)
    run(['rm', '-rf', os.path.join(CLONE_DIR, full.replace('/', '__') + '.git')])
