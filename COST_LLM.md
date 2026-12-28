# Lab 6 LLM Cost and Performance Notes

## Deployment choice
This implementation uses the lab's local/GHCR-friendly path rather than requiring Azure credentials. The gateway container is configured for a modest local runtime (target: 2 vCPU and 4 GiB RAM); Ollama model memory requirements depend on the selected model and quantization.

## Cost per million tokens
For a local deployment, direct cloud inference cost is **$0 per million tokens** when run on already-owned hardware. This does not mean compute is free: electricity, hardware depreciation, and operator time are excluded. If hosted on a paid VM, calculate:

`cost_per_1M_tokens = (hourly_instance_price * measured_hours) / (measured_tokens / 1_000_000)`

Record the actual instance price and measured token count before claiming a cloud cost. Do not substitute an invented benchmark.

## Benchmark
Run `python benchmark.py --url http://localhost:8001 --repeats 5` after pulling the model. The script records end-to-end response latency and approximate output characters/second. These are not true tokenizer-based tokens/sec; use model telemetry or a tokenizer for a formal token throughput result.
