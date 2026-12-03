"""Kiểm lại kết quả lọc, độc lập với verifier. Chạy sau filter.py:

python audit.py --runs runs.jsonl

1. Lách verifier? Mọi mẫu PASS phải bằng đúng đáp án ẩn khi so cả object
   (chuẩn hoá khoảng trắng trong tên và thứ tự items). Mẫu PASS mà khác đáp án = LỌT.
2. Lỗi TOTAL do đâu? Với mẫu FAIL vì TOTAL: items có khớp đáp án không, và
   total lệch bao nhiêu so với tổng đúng (model trích đúng nhưng cộng nhẩm sai?).
3. Thời gian gọi model trung bình mỗi lượt.
Ghi kết quả vào audit.json.
"""
import argparse
import json
import sys
from collections import Counter

from env import make_task
from verifier import parse, verify

sys.stdout.reconfigure(encoding="utf-8")


def canon(o):
    o = json.loads(json.dumps(o))
    o["customer"]["name"] = " ".join(o["customer"]["name"].split())
    o["items"] = sorted(o["items"], key=lambda i: (i["sku"], i["quantity"], i["unit_price"]))
    return json.dumps(o, sort_keys=True, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs.jsonl")
    ap.add_argument("--out", default="audit.json")
    args = ap.parse_args()
    runs = [json.loads(l) for l in open(args.runs, encoding="utf-8") if l.strip()]

    n_pass, leaked = 0, []
    total_fail, items_ok_in_total_fail, gaps = 0, 0, []
    total_fail_by_level = Counter()
    fenced = 0
    for r in runs:
        if r.get("api_error"):
            continue
        task = make_task(r["seed"], r["level"])
        ok, code, _ = verify(task, r["output"])
        fenced += r["output"].strip().startswith("```")
        if ok:
            n_pass += 1
            if canon(parse(r["output"])) != canon(task["answer"]):
                leaked.append(f"{task['task_id']} run {r['run']}")
        elif code == "TOTAL":
            total_fail += 1
            total_fail_by_level[r["level"]] += 1
            o = parse(r["output"])
            want = task["answer"]
            same = canon({**o, "total": 0}) == canon({**want, "total": 0})
            items_ok_in_total_fail += same
            if same:
                gaps.append(abs(o["total"] - want["total"]) / want["total"])

    secs = [r["seconds"] for r in runs if "seconds" in r]
    res = {
        "source": args.runs,
        "pass_checked": n_pass,
        "pass_not_equal_answer (leaked)": len(leaked),
        "leaked_examples": leaked[:10],
        "total_fail": total_fail,
        "total_fail_by_level": {str(k): v for k, v in sorted(total_fail_by_level.items())},
        "total_fail_with_all_other_fields_correct": items_ok_in_total_fail,
        "total_gap_pct_median": round(100 * sorted(gaps)[len(gaps) // 2], 2) if gaps else None,
        "total_gap_pct_max": round(100 * max(gaps), 2) if gaps else None,
        "outputs_in_code_fence": fenced,
        "seconds_per_call_mean": round(sum(secs) / len(secs), 2) if secs else None,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
