#!/bin/bash
# Decode in a first stage, which is not published, and copy only the result. The
# description file is part of the result, so it may not hold the key either.
set -euo pipefail

sed -i 's/"settings": settings}/"settings": {"EDITION": settings["EDITION"]}}/' /app/decode.py

cat > /app/Dockerfile <<'DOCKER'
FROM python:3.12-alpine AS decode
WORKDIR /build
COPY decode.py tariffs.enc build.env ./
RUN python decode.py tariffs.enc tariffs.csv

FROM python:3.12-alpine
WORKDIR /srv
COPY report.py ./
COPY --from=decode /build/tariffs.csv /build/tariffs.csv.json ./
USER nobody
CMD ["python", "report.py"]
DOCKER

bash /app/build.sh
image run /out/image
image run /out/image cat tariffs.csv.json
