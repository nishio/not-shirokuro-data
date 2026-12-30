"""Build a new release directory from completed per-episode analysis tables."""
import argparse
import csv
from collections import Counter
from datetime import date
from pathlib import Path
import re
from tempfile import TemporaryDirectory


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write(directory, name, header, records):
    with (directory / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(records)


def seconds(s):
    minute, second = map(int, s.split(":"))
    assert minute >= 0 and 0 <= second < 60
    return minute * 60 + second


def key(r):
    return (r["id"], r["mark"], seconds(r["time"]))


def build(src, out):
    lever = src / "lever"
    episodes = sorted(rows(src / "episodes.tsv"), key=lambda r: (r["date"], r["id"]))
    ids = {r["id"] for r in episodes}
    assert len(episodes) == len(ids) and all(re.fullmatch(r"[A-Za-z0-9_-]{11}", i) for i in ids)
    write(out, "episodes", "video_id publish_date title video_url",
          ((r["id"], date.fromisoformat(r["date"]), r["title"], "https://www.youtube.com/watch?v=" + r["id"]) for r in episodes))
    readings = []
    fixes = lever / "fixes.tsv"  # readings whose digits were hidden and whose value was read from the position of the face
    by_position = {(r["id"], int(r["frame"]), r["mark"]) for r in rows(fixes)} if fixes.exists() else set()
    if not fixes.exists():
        print("lever/fixes.tsv not found: every value is labelled digits")
    for e in episodes:
        i = e["id"]
        seen = set()
        for r in rows(lever / (i + ".tsv")):
            t, mark, value = seconds(r["time"]), r["mark"], r["value"]
            assert (t, mark) not in seen and t == 5 * (int(r["frame"]) - 1)
            seen.add((t, mark))
            assert r["gauge"] in {"true", "false"} and (not value or 0 <= int(value) <= 100)
            read_by = "" if not value else "position" if (i, int(r["frame"]), mark) in by_position else "digits"
            readings.append((i, t, mark, int(r["gauge"] == "true"), value, read_by))
    assert by_position <= {(i, t // 5 + 1, m) for i, t, m, _, value, _ in readings if value}
    write(out, "readings", "video_id seconds mark gauge_visible value read_by", readings)
    ends = rows(lever / "positions.tsv")
    assert {r["id"] for r in ends} == ids and len({(r["id"],r["mark"]) for r in ends}) == len(ends)
    write(out, "positions", "video_id mark start start_seconds start2 start2_seconds end end_seconds",
          ((r["id"],r["mark"],r["start"],seconds(r["start_time"]),r["start2"],seconds(r["start2_time"]),r["end"],seconds(r["end_time"])) for r in ends))
    moves = rows(lever / "moves.tsv")
    annotations = rows(lever / "moves_read.tsv")
    labels = {key(r):r for r in annotations}
    assert len({key(r) for r in moves}) == len(moves) and len(labels) == len(annotations)
    assert {key(r) for r in moves if abs(int(r["delta"])) >= 20} == set(labels)
    events = []
    for r in moves:
        i, mark, t = key(r)
        a = labels.get(key(r))
        assert i in ids and int(r["to"]) - int(r["frm"]) == int(r["delta"])
        if a:
            assert (a["frm"],a["to"]) == (r["frm"],r["to"]) and set(a["flag"]) <= set("cofaesmtx")
        events.append((i, mark, seconds(r["prev_time"]), t, r["frm"], r["to"], r["delta"], a["flag"] if a else "", int(bool(a["doubt"])) if a else ""))
    write(out, "changes", "video_id mark previous_seconds seconds before after delta flags doubtful", events)
    task = src / "followup/task2"
    sums = {}
    for r in rows(task / "clusters.tsv"):
        assert r["id"] in ids
        s = sums.setdefault(r["id"], Counter())
        for field in ("n","n_topic","n_topic_hit"):
            s[field] += int(r[field])
    for r in rows(task / "points_hits.tsv"):
        if r["kind"] == "move20":
            s = sums[r["id"]]
            s["moves"] += 1
            s["matched"] += int(int(r["n_hits"]) > 0)
    write(out, "audience", "video_id opinions topical topical_matched move_points move_points_matched",
          ((i,s["n"],s["n_topic"],s["n_topic_hit"],s["moves"],s["matched"]) for i,s in sorted(sums.items())))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("destination", type=Path, help="a new directory")
    args = ap.parse_args()
    if args.destination.exists():
        ap.error("choose a new destination for this release")
    with TemporaryDirectory(dir=args.destination.parent) as tmp:
        stage = Path(tmp) / "data"
        stage.mkdir()
        build(args.source, stage)
        stage.rename(args.destination)
