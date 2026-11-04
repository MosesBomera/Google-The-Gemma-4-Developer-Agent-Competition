"""Write the fixed experiment 00 dev set to dev-set.txt.

One random.Random(0) generator is shared across the repos, drawing in the
order of DEV_TASKS_PER_REPO, so changing that order changes the selection.

Usage: python3 experiments/experiment-00/select_dev_set.py
"""

import json
import random
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS_PATH = HERE.parents[1] / "data" / "tasks.jsonl"
OUTPUT_PATH = HERE / "dev-set.txt"

DEV_TASKS_PER_REPO = {
    "fastapi/fastapi": 5,
    "Textualize/rich": 4,
    "psf/requests": 2,
    "encode/httpx": 1,
}


def select_dev_set(tasks_path: Path) -> list[str]:
    ids_by_repo = defaultdict(list)
    with tasks_path.open(encoding="utf-8") as tasks:
        for line in tasks:
            task = json.loads(line)
            ids_by_repo[task["repo"]].append(task["instance_id"])

    rng = random.Random(0)
    selected = []
    for repo, count in DEV_TASKS_PER_REPO.items():
        selected.extend(rng.sample(sorted(ids_by_repo[repo]), count))
    return selected


if __name__ == "__main__":
    dev_set = select_dev_set(TASKS_PATH)
    OUTPUT_PATH.write_text("\n".join(dev_set) + "\n", encoding="utf-8")
    print(f"Wrote {len(dev_set)} task IDs to {OUTPUT_PATH}")
