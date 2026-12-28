# Lab 6 – LLM performance and cost

> Evidence status: measurements below must be filled from actual runs. Do not submit estimates as measured results.

## Benchmark results

| Environment | Model | Hardware / limits | Concurrency | TTFT (s) | Generated tokens/s | Cost per 1M tokens |
|---|---|---|---:|---:|---:|---:|
| Laptop (Part 1) | [model from choose_model] | [CPU or GPU; RAM] | 1 | TBD | TBD | N/A |
| Laptop (Part 1) | [model from choose_model] | [CPU or GPU; RAM] | 4 | TBD | TBD | N/A |
| Cloud-size simulation (Option B) | qwen2.5:3b | 2 vCPU, 4 GiB | 1 | TBD | TBD | TBD |
| Cloud-size simulation (Option B) | qwen2.5:3b | 2 vCPU, 4 GiB | 4 | TBD | TBD | TBD |

## Cost method

For an hourly price of $0.216 and measured aggregate generation throughput T tokens/second:

`cost per 1M output tokens = 0.216 / (T × 3600) × 1,000,000`

Use the measured throughput from the benchmark, not an assumed value. The $0.216/hour figure is the assignment's reference price for 2 vCPU and 4 GiB while running; verify the current provider price before final submission.

## Cold start and hosted API comparison

Record the actual time from container start until `/v1/models` responds and the first completion succeeds. With scale-to-zero hosting, idle compute may cost less, but the first request waits for the cold start. A hosted API is likely cheaper when usage is low or bursty and the cost of keeping a self-managed instance warm exceeds the per-token API price.

## Run evidence

- Laptop benchmark: [paste command output]
- Cloud-size benchmark: [paste command output]
- Cold start: [measured duration]
- Provider and region: [fill in]
