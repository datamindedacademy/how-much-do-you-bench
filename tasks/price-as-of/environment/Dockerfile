FROM hmdyb-task-base:1

RUN pip install --no-cache-dir duckdb==1.4.1 polars==1.35.1 pyarrow==22.0.0

WORKDIR /app
COPY report.sql run_report.sh /app/
COPY make_shop.py /tmp/
RUN python /tmp/make_shop.py /app/shop.duckdb \
 && rm /tmp/make_shop.py \
 && bash /app/run_report.sh

# A git repo, so a harness that takes its file list from git can find the files.
RUN cd /app \
 && printf '*.duckdb\nout/\n' > .gitignore \
 && git init -q \
 && git config user.email fixtures@example.com \
 && git config user.name fixtures \
 && git add -A \
 && git commit -qm "task fixtures"

ENTRYPOINT []
CMD ["sleep", "infinity"]
