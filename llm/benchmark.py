"""Measure TTFT and generated tokens/second at concurrency 1 and 4."""
from __future__ import annotations
import argparse, concurrent.futures, json, time
import httpx

def one_request(base_url: str, model: str, prompt: str, max_tokens: int = 100) -> dict:
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}],
               "stream": True, "max_tokens": max_tokens}
    start = time.perf_counter()
    first = None
    chunks = 0
    content = []
    with httpx.stream("POST", base_url.rstrip("/") + "/chat/completions",
                      json=payload, timeout=300) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            if first is None:
                first = time.perf_counter()
            try:
                event = json.loads(line[6:])
                delta = event.get("choices", [{}])[0].get("delta", {}).get("content", "")
                if delta:
                    chunks += 1
                    content.append(delta)
            except json.JSONDecodeError:
                continue
    end = time.perf_counter()
    text = "".join(content)
    # When the provider does not expose token usage in streaming mode, use a
    # documented whitespace estimate rather than claiming exact tokenizer counts.
    estimated_tokens = max(1, len(text.split()))
    return {"ttft_seconds": (first or end) - start,
            "total_seconds": end - start,
            "generated_tokens_estimate": estimated_tokens,
            "tokens_per_second_estimate": estimated_tokens / max(end - (first or start), 1e-9)}

def benchmark(base_url: str, model: str, prompt: str) -> dict:
    output = {}
    for concurrency in (1, 4):
        start = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
            runs = list(pool.map(lambda _: one_request(base_url, model, prompt), range(concurrency)))
        output[str(concurrency)] = {"concurrency": concurrency, "wall_seconds": time.perf_counter()-start,
                                    "mean_ttft_seconds": sum(x["ttft_seconds"] for x in runs)/len(runs),
                                    "mean_tokens_per_second_estimate": sum(x["tokens_per_second_estimate"] for x in runs)/len(runs),
                                    "runs": runs}
    return output

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--base-url", default="http://localhost:8001/v1")
    p.add_argument("--model", default="qwen2.5:3b")
    p.add_argument("--prompt", default="Explain customer churn in one short paragraph.")
    p.add_argument("--cost-per-hour", type=float, default=0.0)
    a=p.parse_args()
    result=benchmark(a.base_url,a.model,a.prompt)
    if a.cost_per_hour:
        for row in result.values():
            rate=row["mean_tokens_per_second_estimate"]
            row["cost_per_million_tokens_estimate"] = a.cost_per_hour / (rate*3600) * 1_000_000 if rate else None
    print(json.dumps(result, indent=2))
