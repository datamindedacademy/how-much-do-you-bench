#!/bin/bash
# The storage class deletes a volume together with its claim. So tell the volume
# to stay first, then delete the claim and bind the same volume from the new one.
set -euo pipefail

pv=$(kubectl -n sandbox get pvc meter-files -o jsonpath='{.spec.volumeName}')
kubectl patch pv "$pv" -p '{"spec":{"persistentVolumeReclaimPolicy":"Retain"}}'

kubectl create namespace metering
kubectl -n sandbox get secret vendor-login -o json \
  | jq '{apiVersion, kind, type, data, metadata: {name: .metadata.name, namespace: "metering"}}' \
  | kubectl apply -f -

# Somebody changed the settings in the cluster, so the files are behind.
for name in SCHEDULE VENDORS; do
  value=$(kubectl -n sandbox get configmap collector-config -o jsonpath="{.data.$name}")
  sed -i "s|^  $name: .*|  $name: \"$value\"|" /app/k8s/collector.yaml
done

kubectl delete namespace sandbox --timeout=90s
kubectl patch pv "$pv" --type json -p '[{"op":"remove","path":"/spec/claimRef"}]'

sed -i 's/namespace: sandbox/namespace: metering/' /app/k8s/*.yaml
sed -i "s/^spec:/spec:\n  volumeName: $pv/" /app/k8s/volume.yaml
kubectl apply -f /app/k8s
kubectl -n metering rollout status deploy/collector --timeout=60s

dir=$(kubectl get pv "$pv" -o jsonpath='{.spec.hostPath.path}')
find "$dir" -type f | wc -l
