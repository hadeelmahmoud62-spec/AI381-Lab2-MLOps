# Churn API - Operations Runbook

## 1. Application Health
Check the API health endpoint:
- GET /health
- Expected response: {"status": "ok"}

## 2. Kubernetes Status
Check pods:
kubectl get pods -n churn

Check deployment:
kubectl get deployment -n churn

Check service:
kubectl get svc -n churn

## 3. Troubleshooting
### Pods are not starting
kubectl describe pods -n churn
kubectl get events -n churn --sort-by=.lastTimestamp

### View application logs
kubectl logs deployment/churn-api -n churn

### Restart deployment
kubectl rollout restart deployment/churn-api -n churn

### Check rollout status
kubectl rollout status deployment/churn-api -n churn

## 4. Rollback
Use Git revert to undo an incorrect GitOps change, then push the revert to the lab5 branch.
Argo CD will reconcile the cluster with Git.

## 5. Scaling
Check autoscaling:
kubectl get hpa -n churn

## 6. Monitoring
Use Grafana dashboards and Prometheus alerts to monitor traffic,
latency, errors, and prediction behavior.
