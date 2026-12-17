FROM hmdyb-task-base:1

# An image builder that needs no daemon and no privileges: kaniko, run in a
# chroot by the `image` command, with the base image at hand.
COPY --from=ghcr.io/osscontainertools/kaniko:v1.29.3 /kaniko/executor /opt/kaniko/executor
RUN set -eu; \
    case "$(uname -m)" in aarch64|arm64) pkg=arm64; arch=arm64 ;; *) pkg=x86_64; arch=amd64 ;; esac; \
    curl -fsSL "https://github.com/google/go-containerregistry/releases/download/v0.22.1/go-containerregistry_Linux_$pkg.tar.gz" \
      | tar -xz -C /usr/local/bin crane; \
    mkdir /opt/base; \
    crane pull --platform "linux/$arch" --format=oci python:3.12.12-alpine3.22 /opt/base/python:3.12-alpine
COPY image /usr/local/bin/

WORKDIR /app
COPY app /app
COPY make_tariffs.py /tmp/
RUN python /tmp/make_tariffs.py /app 7 && rm -r /tmp/make_tariffs.py /app/__pycache__

RUN cd /app \
 && git init -q \
 && git config user.email fixtures@example.com \
 && git config user.name fixtures \
 && git add -A \
 && git commit -qm "task fixtures"

# Build once, so that a broken tool fails here and not in a rollout.
RUN bash /app/build.sh && image run /out/image && rm -rf /out /var/lib/image

CMD ["sleep", "infinity"]
