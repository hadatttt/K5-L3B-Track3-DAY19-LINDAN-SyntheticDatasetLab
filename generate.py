"""Sinh output: cho model làm mỗi task k lượt, ghi tất cả vào runs.jsonl (chưa chấm).

Model thật: bất kỳ endpoint OpenAI-compatible miễn phí, ví dụ
  Groq:   --base-url https://api.groq.com/openai/v1 --model llama-3.1-8b-instant --key-env GROQ_API_KEY
  Gemini: --base-url https://generativelanguage.googleapis.com/v1beta/openai --model gemini-3.1-flash-lite --key-env GEMINI_API_KEY
  Ollama: --base-url http://localhost:11434/v1 --model qwen2.5:3b
Chạy thử pipeline không cần mạng: --mock (model giả, KHÔNG dùng số này trong README).

Ví dụ: python generate.py --tasks 20 --k 4 --levels 1 2 3 --mock
"""
import argparse
import copy
import json
import os
import random
import sys
import time
import urllib.request

from env import make_task

sys.stdout.reconfigure(encoding="utf-8")


def call_openai_compat(base_url, model, key, prompt, temperature):
    body = json.dumps({"model": model, "temperature": temperature,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {key or 'none'}"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            # 429: rate limit của free tier; 5xx: server quá tải tạm thời
            if (e.code == 429 or e.code >= 500) and attempt < 4:
                time.sleep(2 ** attempt * 5)
                continue
            raise
        except (TimeoutError, urllib.error.URLError) as e:  # request treo / rớt mạng
            if attempt < 4:
                print(f"  thử lại sau lỗi: {type(e).__name__}", flush=True)
                time.sleep(5)
                continue
            raise


def call_mock(task, rng):
    """Model giả: đúng ~60%, còn lại mắc một lỗi điển hình. Chỉ để test pipeline."""
    o = copy.deepcopy(task["answer"])
    r = rng.random()
    if r < 0.6:
        out = json.dumps(o, ensure_ascii=False)
        return "```json\n" + out + "\n```" if rng.random() < 0.3 else out
    if r < 0.7:
        return "Kết quả:\n" + json.dumps(o, ensure_ascii=False)
    if r < 0.8:
        o["total"] += 1000
    elif r < 0.9:
        o["items"].append({"sku": "SP-199", "quantity": 1, "unit_price": 5000})
        o["total"] += 5000
    else:
        d = o["order_date"].split("-")
        o["order_date"] = f"{d[2]}/{d[1]}/{d[0]}"
    return json.dumps(o, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", type=int, default=20, help="số seed mỗi level")
    ap.add_argument("--k", type=int, default=4, help="số lượt mỗi task")
    ap.add_argument("--levels", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--seed-start", type=int, default=0)
    ap.add_argument("--base-url")
    ap.add_argument("--model", default="mock")
    ap.add_argument("--key-env", help="tên biến môi trường chứa API key")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--out", default="runs.jsonl")
    args = ap.parse_args()
    if not args.mock and not args.base_url:
        ap.error("cần --base-url (model thật) hoặc --mock")
    model = "mock" if args.mock else args.model
    key = os.environ.get(args.key_env) if args.key_env else None
    rng = random.Random(1234)

    n = 0
    with open(args.out, "a", encoding="utf-8") as f:
        for level in args.levels:
            for seed in range(args.seed_start, args.seed_start + args.tasks):
                task = make_task(seed, level)
                for run in range(args.k):
                    try:
                        t0 = time.time()
                        if args.mock:
                            out = call_mock(task, rng)
                        else:
                            out = call_openai_compat(args.base_url, model, key, task["prompt"], args.temperature)
                        err = None
                    except Exception as e:  # ghi lại lỗi gọi API, không bỏ im lặng
                        out, err = None, f"{type(e).__name__}: {e}"
                    f.write(json.dumps({"task_id": task["task_id"], "seed": seed, "level": level,
                                        "run": run, "model": model, "temperature": args.temperature,
                                        "output": out, "api_error": err,
                                        "seconds": round(time.time() - t0, 1)}, ensure_ascii=False) + "\n")
                    f.flush()
                    n += 1
                print(f"{task['task_id']}: {args.k} lượt", flush=True)
    print(f"Đã ghi {n} lượt vào {args.out}")


if __name__ == "__main__":
    main()
