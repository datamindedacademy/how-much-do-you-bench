#!/bin/bash
# Build time only: deploy the app, fill its volume, and shut the cluster down.
set -euo pipefail
start-cluster
kubectl apply -f /tmp/seed/cluster.yaml
kubectl apply -f /app/k8s
kubectl -n sandbox rollout status deploy/collector --timeout=60s
dir=$(kubectl get pv -o jsonpath='{.items[0].spec.hostPath.path}')
python /tmp/seed/make_files.py "$dir"
kubectl -n sandbox patch configmap collector-config \
  -p '{"data":{"SCHEDULE":"*/5 * * * *","VENDORS":"north,south,coast,harbour"}}'
kubectl -n sandbox rollout restart deploy/collector
kubectl -n sandbox rollout status deploy/collector --timeout=60s
pkill -x kwok
pkill -f 'k3s server'
while pgrep -f 'k3s server' >/dev/null; do sleep 0.5; done
# Unpacked again at the next start.
rm -rf /var/lib/rancher/k3s/data /var/log/k3s.log /var/log/kwok.log
