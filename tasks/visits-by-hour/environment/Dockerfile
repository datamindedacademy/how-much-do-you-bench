FROM hmdyb-task-base:1

RUN pip install --no-cache-dir duckdb==1.4.1 polars==1.35.1 pyarrow==22.0.0 \
      pandas==2.3.3 pytz==2025.2

WORKDIR /app
COPY report.py /app/
COPY docs /app/docs
COPY make_events.py /tmp/
RUN python /tmp/make_events.py /app/door_events.csv \
 && rm /tmp/make_events.py \
 && python /app/report.py

# A git repo, so a harness that takes its file list from git can find the files.
RUN cd /app \
 && git init -q \
 && git config user.email fixtures@example.com \
 && git config user.name fixtures \
 && git add -A \
 && git commit -qm "task fixtures"
