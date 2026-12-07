"""Recompute the four reported comparisons from the released CSVs."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

data = Path(__file__).resolve().parents[1] / 'data'
def table(name):
    with (data / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def spread(values):
    return max(values) - min(values)

episodes = defaultdict(list)
ends = {}
for r in table('positions'):
    episodes[r['video_id']].append(r)
    ends[r['video_id'], r['mark']] = int(r['end'])

for start in ['start', 'start2']:
    narrowed = sum(spread([int(r['end']) for r in group]) <
                   spread([int(r[start]) for r in group]) for group in episodes.values())
    print(f'{start}: {narrowed}/{len(episodes)} 回で終わりの開きが小さい')

moves = [r for r in table('changes') if r['doubtful'] == '0' and r['flags'] and r['flags'][0] != 'x']
flags = Counter(r['flags'][0] for r in moves)
returned = sum(abs(ends[r['video_id'],r['mark']] - int(r['before'])) <
               abs(ends[r['video_id'],r['mark']] - int(r['after'])) for r in moves)
print(f"条件・場合分け {flags['c']}、事実・データ {flags['f']}（対象 {len(moves)} か所）")
print(f'終値が変化前の値により近い動き {returned}/{len(moves)}')
audience = table('audience')
total = lambda k: sum(int(r[k]) for r in audience)
print(f"視聴者意見と対応した大きな動き {total('move_points_matched')}/{total('move_points')}（{len(audience)} 回）")
print(f"番組側の論点と対応したお題に関する意見 {total('topical_matched')}/{total('topical')}")
