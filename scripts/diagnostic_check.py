"""Evaluate diagnostic leads on authored synthetic messages, without any real profile."""

import asyncio
import re
from collections import Counter
from pathlib import Path

from fleet.diagnostics import diagnose

BASELINE = r"\b(?:error|fault|failed|failure|timeout|shutdown|jam|lost communication|unable|paused|warning|runout|traceback)\b|!!"
FIXTURES = Path(__file__).resolve().parents[1] / "tests"


class Source:
    profile = {}

    def __init__(self, events):
        self.events = events

    async def request(self, path, **kwargs):
        if path == "/server/gcode_store":
            return {"gcode_store": self.events}
        raise RuntimeError("Offline fixture")

    async def objects(self, *args, **kwargs):
        return []

    async def query(self, *args, **kwargs):
        raise RuntimeError("Offline fixture")

    async def cached(self, *args, **kwargs):
        raise RuntimeError("Offline fixture")


def cases(split):
    for line in (FIXTURES / f"diagnostic_{split}.txt").read_text(encoding="utf8").splitlines():
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            stack = line[1:-1]
            continue
        sign, message = line.split(" ", 1)
        assert sign in ("+", "-")
        yield stack, sign == "+", message


async def evaluate(split):
    scores = {}
    wrong = []
    for stack, truth, msg in cases(split):
        p = Source([{"time": 123, "message": msg, "type": "response"}])
        result = await diagnose(p, "general")
        assert "error" not in result["observations"]["console"]
        actual = bool(result["timestamped_error_matches"])
        baseline = bool(re.search(BASELINE, msg, re.I))
        scores.setdefault(stack, [Counter(), Counter()])
        for i, found in enumerate((baseline, actual)):
            key = ("T" if found == truth else "F") + ("P" if found else "N")
            scores[stack][i][key] += 1
        if actual != truth:
            wrong.append((stack, "miss" if truth else "false positive", msg))
    return scores, wrong


async def main():
    for split in ("development", "challenge", "review"):
        scores, wrong = await evaluate(split)
        print(split, "TP / FP / FN / TN, RC3 then current")
        for stack, rows in scores.items():
            print(stack, *[[c[k] for k in ("TP", "FP", "FN", "TN")] for c in rows])
        for row in wrong:
            print(*row)


if __name__ == "__main__":
    asyncio.run(main())
