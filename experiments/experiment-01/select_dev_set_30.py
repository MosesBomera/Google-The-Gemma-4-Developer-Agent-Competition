"""Write the experiment 01 30-task dev set to dev-set-30.txt (plan task 2.1).

Keeps the 12 tasks of dev-set-12.txt and adds 18 tasks that Gluzdov's audit marks
sound (reference/task_soundness.csv, sound == 1), to reach the per-repo targets.
For each repo, in the order of TARGET_PER_REPO, the remaining sound IDs are sorted
and shuffled by one shared random.Random(0); the first ones not in REPLACED are taken.
A task that fails our sandbox check goes into REPLACED with its reason, and the next
task in the same shuffle takes its place.

Usage: python3 experiments/experiment-01/select_dev_set_30.py
"""

import csv
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOUNDNESS_CSV = HERE / "reference" / "task_soundness.csv"
DEV_12 = HERE / "dev-set-12.txt"
OUTPUT_PATH = HERE / "dev-set-30.txt"

TARGET_PER_REPO = {
    "fastapi/fastapi": 16,
    "Textualize/rich": 11,
    "psf/requests": 2,
    "encode/httpx": 1,
}

# Task ID -> why it was replaced, added when our sandbox check fails a task.
REPLACED: dict[str, str] = {
    "rich_3064": "reference patch fails in our sandbox: exact ANSI colours differ (Pygments version); check 2026-11-06",
    "rich_3296": "reference patch fails in our sandbox: exact ANSI colours differ (Pygments version); check 2026-11-06",
    "rich_4079": "reference patch fails in our sandbox: exact ANSI colours differ (Pygments version); check 2026-11-06, pass 2",
}


def select_dev_set() -> list[str]:
    with SOUNDNESS_CSV.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    sound = {row["task_id"]: row["repo"] for row in rows if row["sound"] == "1"}
    kept = DEV_12.read_text(encoding="utf-8").split()
    unsound = [task for task in kept if task not in sound]
    assert not unsound, f"dev-set-12 tasks not sound in the audit: {unsound}"

    rng = random.Random(0)
    selected = list(kept)
    for repo, target in TARGET_PER_REPO.items():
        have = sum(sound[task] == repo for task in kept)
        candidates = sorted(task for task, r in sound.items() if r == repo and task not in kept)
        rng.shuffle(candidates)
        extra = [task for task in candidates if task not in REPLACED][: target - have]
        assert len(extra) == target - have, f"Not enough sound {repo} tasks"
        selected.extend(extra)

    counts = Counter(sound[task] for task in selected)
    assert dict(counts) == TARGET_PER_REPO, counts
    assert len(set(selected)) == len(selected) == sum(TARGET_PER_REPO.values())
    return selected


if __name__ == "__main__":
    dev_set = select_dev_set()
    OUTPUT_PATH.write_text("\n".join(dev_set) + "\n", encoding="utf-8")
    print(f"Wrote {len(dev_set)} task IDs to {OUTPUT_PATH}")
    for task in dev_set:
        print(" ", task)
