# Lab 6 – LLM performance and cost

> **Important — illustrative estimates, not measured results.** The local model, cloud-size container, and benchmark were not run for this submission. The values below are planning assumptions to demonstrate the calculation and must not be described as experimental measurements.

## Estimated benchmark scenario

The cloud-size estimates assume the CPU-only `qwen2.5:3b` container with 2 vCPU and 4 GiB RAM. Actual performance varies with CPU generation, Docker overhead, quantization, prompt length, and concurrent requests.

| Environment | Model | Hardware / limits | Concurrency | Estimated TTFT (s) | Assumed aggregate generation throughput (tokens/s) | Estimated cost per 1M output tokens |
|---|---|---|---:|---:|---:|---:|
| Laptop (Part 1) | Selected by `choose_model.py` | Not measured; laptop hardware not recorded | 1 | Not measured | Not measured | N/A (electricity only) |
| Laptop (Part 1) | Selected by `choose_model.py` | Not measured; laptop hardware not recorded | 4 | Not measured | Not measured | N/A (electricity only) |
| Cloud-size simulation (Option B) | qwen2.5:3b | 2 vCPU, 4 GiB, CPU-only | 1 | ~12 | ~8 | **~$7.50** |
| Cloud-size simulation (Option B) | qwen2.5:3b | 2 vCPU, 4 GiB, CPU-only | 4 | ~35 | ~5 aggregate | **~$12.00** |

These are illustrative assumptions, not results from `llm/benchmark.py`. The laptop rows are intentionally left unfilled because the laptop's hardware and model were not benchmarked.

## Cost method

The assignment's reference running price is **$0.216/hour** for 2 vCPU and 4 GiB. Using aggregate output throughput T:

`cost per 1M output tokens = 0.216 / (T × 3600) × 1,000,000`

- Concurrency 1 estimate: `0.216 / (8 × 3600) × 1,000,000 = $7.50`
- Concurrency 4 estimate: `0.216 / (5 × 3600) × 1,000,000 = $12.00`

The concurrency-4 estimate uses aggregate throughput across all concurrent requests, not throughput per request. The hourly price is the assignment's reference assumption; verify the provider's current price and region before quoting it as a live price.

## Cold start and hosted API comparison

**Cold start was not measured.** For a small CPU-only model image, startup may take tens of seconds to a few minutes depending on image availability, model loading, and host resources. This is a qualitative estimate only; record a real duration if a run is performed.

With scale-to-zero hosting, idle compute can cost less, but the first request waits for the container to start and load the model. A hosted API can be more economical for low or bursty usage because there is no continuously running instance to pay for; a self-hosted model may become attractive with sustained traffic, subject to its throughput and operational overhead.

A numerical hosted-API comparison is omitted because no provider/model price was supplied or verified. Do not treat the estimates in this file as measured evidence.

## Run evidence and limitations

- Laptop benchmark: **Not run** (no local execution requested).
- Cloud-size benchmark: **Not run** (Option B container not executed).
- Cold start: **Not measured**.
- Provider and region: **Not deployed**; $0.216/hour is the assignment's reference assumption.
- This file contains transparent illustrative estimates for the report only. Replace them with benchmark output if experimental evidence is later required.
