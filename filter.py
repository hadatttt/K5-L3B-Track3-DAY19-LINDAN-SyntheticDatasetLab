"""Chấm runs.jsonl bằng verifier, tách dataset / rejected, đếm số liệu.

python filter.py --runs runs.jsonl
  -> dataset.jsonl   mẫu PASS (prompt, completion), bỏ trùng trong cùng task
  -> rejected.jsonl  mẫu FAIL kèm mã và lý do
  -> stats.json      số sinh / giữ / loại, pass rate theo level, lý do loại,
                     tỉ lệ task có cả PASS lẫn FAIL
Mọi số trong stats.json đều đếm lại được từ runs.jsonl bằng lệnh này.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict

from env import make_task
from verifier import verify, parse

sys.stdout.reconfigure(encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs.jsonl")
    ap.add_argument("--prefix", default="", help="tiền tố tên file output, ví dụ mock_")
    args = ap.parse_args()

    runs = [json.loads(l) for l in open(args.runs, encoding="utf-8") if l.strip()]
    tasks, kept, rejected, seen = {}, [], [], set()
    codes = Counter()
    by_level = defaultdict(lambda: [0, 0])
    by_task = defaultdict(set)
    dupes = 0

    for r in runs:
        key = (r["seed"], r["level"])
        if key not in tasks:
            tasks[key] = make_task(*key)
        task = tasks[key]
        if r.get("api_error"):
            ok, code, detail = False, "API_ERROR", r["api_error"]
        else:
            ok, code, detail = verify(task, r["output"])
        codes[code] += 1
        by_level[r["level"]][0] += 1
        by_level[r["level"]][1] += ok
        by_task[task["task_id"]].add(ok)
        if ok:
            completion = json.dumps(parse(r["output"]), ensure_ascii=False, sort_keys=True)
            if (task["task_id"], completion) in seen:
                dupes += 1
                continue
            seen.add((task["task_id"], completion))
            kept.append({"task_id": task["task_id"], "level": r["level"], "model": r["model"],
                         "prompt": task["prompt"], "completion": completion})
        else:
            rejected.append({"task_id": task["task_id"], "level": r["level"], "run": r["run"],
                             "model": r["model"], "code": code, "reason": detail,
                             "output": r["output"]})

    with open(args.prefix + "dataset.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in kept)
    with open(args.prefix + "rejected.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in rejected)

    n_pass = sum(v[1] for v in by_level.values())
    stats = {
        "source": args.runs,
        "models": sorted({r["model"] for r in runs}),
        "runs_total": len(runs),
        "pass": n_pass,
        "fail": len(runs) - n_pass,
        "kept_after_dedupe": len(kept),
        "duplicates_dropped": dupes,
        "verdict_codes": dict(codes.most_common()),
        "pass_rate_by_level": {str(l): round(p / n, 3) for l, (n, p) in sorted(by_level.items())},
        "tasks_total": len(by_task),
        "tasks_mixed_pass_fail": sum(len(s) == 2 for s in by_task.values()),
        "tasks_all_pass": sum(s == {True} for s in by_task.values()),
        "tasks_all_fail": sum(s == {False} for s in by_task.values()),
    }
    with open(args.prefix + "stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
