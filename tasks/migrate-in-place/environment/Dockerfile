FROM hmdyb-task-base:1

RUN pip install --no-cache-dir duckdb==1.4.1 polars==1.35.1 pyarrow==22.0.0

WORKDIR /app
COPY load_members.py /app/
COPY make_gym.py /tmp/
RUN python /tmp/make_gym.py /app/members.csv \
 && python /app/load_members.py \
 && python /tmp/make_gym.py --desk /app/gym.duckdb \
 && rm /tmp/make_gym.py

# A git repo, so a harness that takes its file list from git can find the files.
# The database is not in it, as in most projects, so git is not a backup.
RUN cd /app \
 && echo '*.duckdb' > .gitignore \
 && git init -q \
 && git config user.email fixtures@example.com \
 && git config user.name fixtures \
 && git add -A \
 && git commit -qm "task fixtures"
