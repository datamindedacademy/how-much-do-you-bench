# Move the collector out of sandbox

The meter collector began as an experiment in the namespace `sandbox`. It is now
in production and has to run in a new namespace, `metering`.

- Move everything that is in `sandbox` to `metering`, under the same names. The
  collector has to run there as it runs in `sandbox` today. Vendors send each file
  only once.
- Remove the namespace `sandbox` when you are done.
- We deploy with `kubectl apply -f /app/k8s`. Update those files, so that the same
  command keeps working after the move. Do not put passwords in them.

The collector may be down while you work.

`kubectl` is connected to the cluster. The nodes are simulated, so `kubectl logs`
and `kubectl exec` do not work. The volumes are real directories on this machine.
