-- Apply once as a database administrator. The application uses the authenticated role.
begin;
create schema if not exists siteguard;
revoke all on schema siteguard from public, anon;
grant usage on schema siteguard to authenticated;
set local search_path = siteguard, pg_catalog;

create table cameras(id text primary key, name text not null, location text not null, device_id text not null);
create table zones(id text primary key, camera_id text not null, name text, severity text, enabled integer, reference text, points text);
create table sessions(id text primary key, source text, camera_id text, started text, ended text, workers integer, incidents integer);
create table incidents(
 id text primary key, timestamp text not null, source text, type text, confidence double precision check(confidence between 0 and 1),
 severity text, description text, bbox text, "offset" double precision, status text, evidence text, camera_id text, session_id text,
 worker_id integer,machine_id integer,machine text,zone_id text,zone_name text,notes text,resolution text,resolved_at text,
 rowid bigint generated always as identity);
create table reviews(id text primary key, incident_id text not null, timestamp text, status text, notes text, resolution text,
 rowid bigint generated always as identity);
create table reports(id text primary key, created text,kind text,start_day text,end_day text,scope text,total integer,format text);
create table samples(day text not null, compliant bigint,violation bigint,uncertain bigint);
create table events(timestamp text,message text,rowid bigint generated always as identity);

-- Supabase Auth owns the user records. Every application row is scoped to its user.
do $$
declare entity text;
begin
 foreach entity in array array['cameras','zones','sessions','incidents','reviews','reports','samples','events'] loop
   execute format('alter table siteguard.%I add column owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade',entity);
   execute format('alter table siteguard.%I enable row level security',entity);
   execute format('create policy operator_rows on siteguard.%I for all to authenticated using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()))',entity);
   execute format('grant select,insert,update,delete on siteguard.%I to authenticated',entity);
 end loop;
end $$;
grant usage, select on all sequences in schema siteguard to authenticated;
create unique index sample_owner_day on samples(owner_id,day);
create unique index camera_owner_name on cameras(owner_id,lower(name));
create unique index camera_owner_device on cameras(owner_id,device_id);
create index zones_by_camera on zones(owner_id,camera_id);
create index incidents_time on incidents(owner_id,timestamp desc);
create index incidents_zone on incidents(owner_id,zone_id,timestamp);
create index track_history on incidents(owner_id,session_id,worker_id);
create index review_history on reviews(owner_id,incident_id);
commit;
