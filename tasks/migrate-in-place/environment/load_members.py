"""First load of the members table, from the sign-up list."""
import duckdb

con = duckdb.connect("/app/gym.duckdb")
con.execute("drop table if exists members")
con.execute("""
    create table members (
        member_id integer primary key,
        name      varchar not null,
        place     varchar,
        phone     varchar,
        joined    varchar,
        note      varchar
    )
""")
con.execute("""
    insert into members
    select * from read_csv('/app/members.csv', header = true, all_varchar = true)
""")
con.close()
