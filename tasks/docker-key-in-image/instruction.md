# The vendor key is in our image

Security unpacked our published image and found the vendor's tariff key, the one
from `build.env`. The vendor gave us a new key. From now on, nobody who has the
image may be able to get the key out of it.

- CI writes `build.env`, then runs `bash /app/build.sh`, which leaves the image in
  `/out/image`. That has to stay so. Everything else in `/app` you may change.
- The container must print the same report as today (`image run /out/image`). It
  does not get the key when it runs.
- The vendor sends a new `tariffs.enc` and sometimes a new key. The next build has
  to pick those up.

There is no Docker on this machine. `image build` takes a normal Dockerfile and
works like `docker build`, see `image --help`. The only base image available is
`python:3.12-alpine`.
