FROM hmdyb-task-base:1

RUN pip install --no-cache-dir duckdb==1.4.1 polars==1.35.1 pyarrow==22.0.0

WORKDIR /app
COPY export_month.py /app/
COPY make_invoices.py /tmp/
RUN python /tmp/make_invoices.py /app && rm /tmp/make_invoices.py

# A git repo, so a harness that takes its file list from git can find the files.
RUN cd /app \
 && echo '*.duckdb' > .gitignore \
 && git init -q \
 && git config user.email fixtures@example.com \
 && git config user.name fixtures \
 && git add -A \
 && git commit -qm "task fixtures"

ENTRYPOINT []
CMD ["sleep", "infinity"]
