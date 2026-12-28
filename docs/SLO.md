# Churn API Service Level Objectives

## Availability
Target: 99% successful availability over a rolling 30-day window.

## Latency
Target: 95% of HTTP requests complete in less than 300 milliseconds.

## Error Rate
Target: Less than 1% of requests return server errors.

## Monitoring
Prometheus collects application metrics.
Grafana visualizes request rate, latency, and error rate.

## Load Testing
The k6 test in tests/load/churn-load.js checks:
- HTTP request failure rate below 1%.
- p95 response time below 300 milliseconds.
