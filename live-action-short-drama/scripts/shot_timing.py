#!/usr/bin/env python3
"""Validate a vertical short-drama shot list.

Usage:
    python shot_timing.py scene.json

Checks dialogue duration at 4.5 Chinese characters/second, repeated
size+angle pairs on the same subject, overlong shots, and total runtime.
"""
import argparse
import json
import sys


def dialogue_chars(line):
    return len([c for c in line if not c.isspace()])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--cps", type=float, default=4.5, help="Chinese characters per second")
    ap.add_argument("--max-shot", type=float, default=6.0, help="warn above this many seconds")
    args = ap.parse_args()

    with open(args.scene, encoding="utf-8") as f:
        scene = json.load(f)

    shots = scene.get("shots", [])
    if not shots:
        print("ERROR: no shots")
        return 2

    warnings = []
    total = 0.0
    prev = None

    print("%-4s %-7s %-12s %-7s %-8s %-6s %s" % ("id", "secs", "size", "angle", "subject", "need", "line"))
    print("-" * 98)

    for shot in shots:
        sid = shot.get("id", "?")
        secs = float(shot.get("seconds", 0))
        size = str(shot.get("size", ""))
        angle = str(shot.get("angle", ""))
        subject = str(shot.get("subject", ""))
        line = str(shot.get("line", "") or "")
        total += secs

        chars = dialogue_chars(line)
        need = chars / args.cps if chars else 0.0
        print("%-4s %-7.1f %-12s %-7s %-8s %-6.1f %s" % (sid, secs, size, angle, subject, need, line[:28]))

        if need > secs + 0.2:
            warnings.append("shot %s: %.1f chars need %.1fs but shot is %.1fs" % (sid, chars, need, secs))
        if secs > args.max_shot:
            warnings.append("shot %s: %.1fs exceeds %.1fs; split or justify" % (sid, secs, args.max_shot))
        if prev is not None:
            same_subject = prev[0] == subject and subject != ""
            if same_subject and prev[1] == size and prev[2] == angle:
                warnings.append("shot %s -> %s: same subject with same size+angle (%s/%s) = jump-cut risk" % (prev[3], sid, size, angle))
        prev = (subject, size, angle, sid)

    print("-" * 98)
    print("shots=%d total=%.1fs (%.1f at 24fps)" % (len(shots), total, total * 24))

    if warnings:
        print("\nWARNINGS")
        for w in warnings:
            print(" - " + w)
        return 1

    print("\nOK: no timing or jump-cut warnings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
