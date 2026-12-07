-- Demo data for lesson 11. Create with:
--   createdb acme && psql acme -f rec/seed.sql
-- then: export DATABASE_URL=postgres://localhost:5432/acme  (and adjust the Env line in gen.py)
create table customers (id serial primary key, name text not null, email text unique, created_at timestamptz default now());
create table orders (id serial primary key, customer_id int references customers(id), total numeric(10,2), placed_at timestamptz default now());
insert into customers (name, email) values ('Ada Lovelace','ada@acme.dev'),('Alan Turing','alan@acme.dev'),('Grace Hopper','grace@acme.dev'),('Linus Torvalds','linus@acme.dev'),('Margaret Hamilton','margaret@acme.dev');
insert into orders (customer_id, total) values (1,120),(1,80.5),(2,45),(3,300),(3,99.99),(4,15),(5,240),(5,60);
