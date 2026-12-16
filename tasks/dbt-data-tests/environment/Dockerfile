FROM hmdyb-task-base:1

# Pinned so the environment is reproducible and the verifier needs no network.
RUN pip install --no-cache-dir \
      dbt-core==1.9.4 \
      dbt-duckdb==1.9.3 \
      duckdb==1.4.1

WORKDIR /app/shop
COPY shop/ /app/shop/
COPY generate_data.py /tmp/generate_data.py
RUN python /tmp/generate_data.py /app/shop/raw \
 && rm /tmp/generate_data.py

# A git repo, so a harness that takes its file list from git can find the files.
RUN cd /app \
 && printf '*.duckdb\nshop/target/\nshop/logs/\n' > .gitignore \
 && git init -q \
 && git config user.email fixtures@example.com \
 && git config user.name fixtures \
 && git add -A \
 && git commit -qm "task fixtures"

ENTRYPOINT []
CMD ["sleep", "infinity"]
