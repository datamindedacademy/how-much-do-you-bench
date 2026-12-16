FROM hmdyb-task-base:1

# A Kubernetes control plane in one binary, and kwok, which plays the nodes.
RUN set -eu; \
    case "$(uname -m)" in aarch64|arm64) k3s=k3s-arm64; arch=arm64 ;; *) k3s=k3s; arch=amd64 ;; esac; \
    curl -fsSL -o /usr/local/bin/k3s "https://github.com/k3s-io/k3s/releases/download/v1.37.3%2Bk3s1/$k3s"; \
    curl -fsSL -o /usr/local/bin/kwok "https://github.com/kubernetes-sigs/kwok/releases/download/v0.8.0/kwok-linux-$arch"; \
    curl -fsSL -o /etc/kwok.yaml https://github.com/kubernetes-sigs/kwok/releases/download/v0.8.0/stage-fast.yaml; \
    chmod +x /usr/local/bin/k3s /usr/local/bin/kwok; \
    ln -s k3s /usr/local/bin/kubectl

ENV KUBECONFIG=/etc/rancher/k3s/k3s.yaml
COPY start-cluster /usr/local/bin/

WORKDIR /app
COPY k8s /app/k8s
COPY cluster.yaml make_files.py seed.sh /tmp/seed/
RUN bash /tmp/seed/seed.sh && rm -rf /tmp/seed

RUN cd /app \
 && git init -q \
 && git config user.email fixtures@example.com \
 && git config user.name fixtures \
 && git add -A \
 && git commit -qm "task fixtures"

# Brings the cluster up with the container.
ENTRYPOINT ["start-cluster"]
CMD ["sleep", "infinity"]
