import sys, json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'src')
import gitpanel
outdir, listfile = sys.argv[1], sys.argv[2]
import os; os.makedirs(outdir, exist_ok=True)
repos = [l.strip() for l in open(listfile) if l.strip()]
done = 0
def job(r):
    gitpanel.build_and_clean(r, outdir)
    return r
with ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 8) as ex:
    for r in ex.map(job, repos):
        done += 1
        if done % 100 == 0:
            print(done, flush=True)
print('ALLDONE', flush=True)
