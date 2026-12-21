create index if not exists timeline_points on siteguard.incidents(owner_id,session_id,"offset",timestamp,rowid) where evidence is not null;
