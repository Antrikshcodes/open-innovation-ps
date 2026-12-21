begin;
create index if not exists incidents_status on siteguard.incidents(owner_id,status,timestamp desc,rowid desc);
create index if not exists incidents_camera on siteguard.incidents(owner_id,camera_id,timestamp desc,rowid desc);
create index if not exists sessions_recent on siteguard.sessions(owner_id,started desc);
commit;
