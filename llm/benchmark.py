"""Measure local gateway time-to-first-response and approximate throughput."""
from __future__ import annotations
import argparse, json, time
import httpx

def run(url: str, prompt: str, repeats: int = 3) -> dict:
    samples=[]
    for _ in range(repeats):
        start=time.perf_counter()
        response=httpx.post(url.rstrip("/")+"/chat",json={"prompt":prompt},timeout=120)
        response.raise_for_status()
        elapsed=time.perf_counter()-start
        payload=response.json()
        chars=len(payload.get("answer",""))
        samples.append({"ttft_seconds":elapsed,"output_chars":chars,
                        "approx_chars_per_second":chars/elapsed if elapsed else 0})
    return {"runs":samples,"mean_ttft_seconds":sum(x["ttft_seconds"] for x in samples)/len(samples),
            "mean_approx_chars_per_second":sum(x["approx_chars_per_second"] for x in samples)/len(samples)}
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--url",default="http://localhost:8001"); p.add_argument("--prompt",default="Explain customer churn in simple words."); p.add_argument("--repeats",type=int,default=3); a=p.parse_args()
    print(json.dumps(run(a.url,a.prompt,a.repeats),indent=2))
