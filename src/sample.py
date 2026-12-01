"""Eligibility screens and funnel. Reads panel JSONs; writes data/derived/sample.json.

Does not compute any outcome contrast (only pre-period screens)."""
import json, glob, os, sys, collections

HUMAN_CH = ['claude', 'cursor', 'codex', 'aider', 'copilot_trailer']
BOT_CH = ['bot_copilot_swe', 'bot_jules', 'bot_devin', 'bot_cursor_bot']
COHORT_MIN, COHORT_MAX = '2025-02', '2025-09'

def madd(m, k):
    y, mo = map(int, m.split('-')); t = y * 12 + mo - 1 + k
    return f'{t // 12:04d}-{t % 12 + 1:02d}'

def months(a, b):
    out = [a]
    while out[-1] < b:
        out.append(madd(out[-1], 1))
    return out

def screens(d, g):
    """Asgari-like screens on the 12 months before g. Returns failing step or None."""
    P = d['panel']
    pre = [madd(g, -k) for k in range(12, 0, -1)]
    if not d.get('oldest_in_clone') or d['oldest_in_clone'] > pre[0]:
        return '1_history'
    ids = set().union(*[set(P.get(m, {}).get('human_ids', [])) for m in pre])
    act = sum(1 for m in pre if P.get(m, {}).get('humans', 0) >= 2)
    if len(ids) < 3 or act < 6:
        return '2_team'
    if sum(1 for m in pre if P.get(m, {}).get('prs_human', 0) >= 1) < 10:
        return '3_pr_cadence'
    fp = sum(P.get(m, {}).get('fp_commits', 0) for m in pre)
    prs = sum(P.get(m, {}).get('prs', 0) for m in pre)
    if fp == 0 or prs / fp < 0.5:
        return '4_pr_workflow'
    return None

def first_month(d, chans):
    ms = [d['first'][k]['month'] for k in chans if k in d.get('first', {})]
    return min(ms) if ms else None

def main(panel_dirs, out):
    funnel = collections.Counter()
    units = []
    seen = set()
    for pdir, role in panel_dirs:
        for f in sorted(glob.glob(f'{pdir}/*.json')):
            d = json.load(open(f))
            if d['repo'] in seen:
                continue
            seen.add(d['repo'])
            funnel[f'{role}:0_candidates'] += 1
            if 'error' in d:
                funnel[f'{role}:x_clone_error'] += 1
                continue
            g_h, g_b = first_month(d, HUMAN_CH), first_month(d, BOT_CH)
            if role == 'treated':
                if g_h is None and g_b is None:
                    funnel['treated:x_no_marker_on_default_branch'] += 1
                    continue
                if g_h and (g_b is None or g_b >= g_h):
                    arm, g = 'trailer', g_h
                else:
                    arm, g = 'botpr', g_b
            else:
                if g_h or g_b:
                    # random frame repo that adopted at some point: kept as a discovery-free treated /
                    # later-treated unit (extra run decided with Neon, see CHANGELOG)
                    funnel['control:has_marker'] += 1
                    if g_h and (g_b is None or g_b >= g_h):
                        arm, g = 'frame_trailer', g_h
                    else:
                        arm, g = 'frame_botpr', g_b
                    if g > COHORT_MAX:
                        fail = screens(d, '2025-02')
                        funnel[f'control:{arm}:later:' + ('eligible' if fail is None else 'x_' + fail)] += 1
                        if fail is None:
                            units.append({'repo': d['repo'], 'arm': 'later_' + arm, 'g': g, 'screen_g': '2025-02'})
                        continue
                    if g < COHORT_MIN:
                        funnel[f'control:{arm}:x_g_before_window'] += 1
                        continue
                    fail = screens(d, g)
                    funnel[f'control:{arm}:' + ('eligible' if fail is None else 'x_' + fail)] += 1
                    if fail is None:
                        units.append({'repo': d['repo'], 'arm': arm, 'g': g, 'screen_g': g})
                    continue
                arm, g = 'never', None
            if arm != 'never' and not (COHORT_MIN <= g <= COHORT_MAX):
                # later-treated repos can still serve as not-yet-treated controls
                if g > COHORT_MAX:
                    fail = screens(d, '2025-02')
                    if fail is None:
                        units.append({'repo': d['repo'], 'arm': 'later_' + arm, 'g': g, 'screen_g': '2025-02'})
                        funnel[f'{role}:later_treated_control'] += 1
                    else:
                        funnel[f'{role}:x_g_out_of_window'] += 1
                else:
                    funnel[f'{role}:x_g_out_of_window'] += 1
                continue
            sg = g if g else '2025-02'
            fail = screens(d, sg)
            if fail:
                funnel[f'{role}:{arm}:x_{fail}'] += 1
                continue
            funnel[f'{role}:{arm}:eligible'] += 1
            units.append({'repo': d['repo'], 'arm': arm, 'g': g, 'screen_g': sg})
    json.dump({'units': units, 'funnel': dict(sorted(funnel.items()))}, open(out, 'w'), indent=1)
    for k, v in sorted(funnel.items()):
        print(f'{k:45s} {v}')

if __name__ == '__main__':
    main([('data/derived/panels', 'treated'), ('data/derived/panels_ctrl', 'control')], 'data/derived/sample.json')
