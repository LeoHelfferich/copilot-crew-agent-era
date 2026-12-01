"""Sampling frame (same for treated and never-marked): repo had merged PRs (non-bot authors) in >= 3 sampled
GH Archive hours of Feb 2024 - Jan 2025 (every 7th hour) by >= 2 distinct authors. Pre-treatment info only."""
import json, glob, collections
def load_frame():
    hours = collections.Counter(); users = collections.defaultdict(set)
    files = glob.glob('data/raw/pre2024/*.json')
    for f in files:
        for r, us in json.load(open(f)).items():
            hours[r] += 1; users[r].update(us)
    return {r for r in hours if hours[r] >= 3 and len(users[r]) >= 2}, len(files)
