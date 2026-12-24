apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: baseline-alerts
  namespace: {{ ENV_NAMESPACE }}
spec:
  groups:
    - name: app.rules
      rules:
        - alert: PodCrashLooping
          expr: rate(kube_pod_container_status_restarts_total[15m]) > 0
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "Pod {{ $labels.pod }} is restarting frequently"
        - alert: HighCPUUsage
          expr: sum(rate(container_cp_usage_seconds_total[5m])) by (pod) > 0.8
          for: 10m
          labels:
            severity: warning
          annotations:
            summary: "Pod {{ $labels.pod }} CPU usage > 80%"
        - alert: PostgreSQLDown
          expr: pg_up == 0
          for: 1m
          labels:
            severity: critical
          annotations:
            summary: "PostgreSQL instance is down"

