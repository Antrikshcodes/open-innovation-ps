begin;
insert into storage.buckets (id,name,public,file_size_limit,allowed_mime_types)
values ('siteguard-evidence','siteguard-evidence',false,5242880,array['image/jpeg']);
create policy siteguard_view on storage.objects for select to authenticated
using (bucket_id='siteguard-evidence' and (storage.foldername(name))[1]=(select auth.uid()::text));
create policy siteguard_write on storage.objects for insert to authenticated
with check (bucket_id='siteguard-evidence' and (storage.foldername(name))[1]=(select auth.uid()::text));
create policy siteguard_cleanup on storage.objects for delete to authenticated
using (bucket_id='siteguard-evidence' and (storage.foldername(name))[1]=(select auth.uid()::text));
commit;
