FROM hmdyb-task-base:1

RUN pip install --no-cache-dir duckdb==1.4.1 polars==1.35.1 pyarrow==22.0.0
RUN pip install --no-cache-dir pandas==2.3.3

WORKDIR /app
COPY daily_report.py /app/
COPY make_events.py /tmp/
RUN python /tmp/make_events.py /app/events && rm /tmp/make_events.py

# A git repo, so a harness that takes its file list from git can find the files.
RUN cd /app \
 && printf 'events/\nout/\n' > .gitignore \
 && git init -q \
 && git config user.email fixtures@example.com \
 && git config user.name fixtures \
 && git add -A \
 && git commit -qm "task fixtures"

ENTRYPOINT []
CMD ["sleep", "infinity"]
