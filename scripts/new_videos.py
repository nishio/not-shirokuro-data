"""Print URLs of supplied YouTube video IDs missing from the release."""
import csv
import re
import sys
from pathlib import Path

with (Path(__file__).resolve().parents[1] / 'data/episodes.csv').open(encoding='utf-8') as f:
    seen = {row['video_id'] for row in csv.DictReader(f)}
for line in sys.stdin:
    vid = line.strip()
    if not vid:
        continue
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}', vid):
        sys.exit('動画IDを1行に1件ずつ指定してください')
    if vid not in seen:
        print('https://www.youtube.com/watch?v=' + vid)
        seen.add(vid)
