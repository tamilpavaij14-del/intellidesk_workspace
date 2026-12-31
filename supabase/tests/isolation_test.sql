-- Story 1.3.6: two-user isolation test (projects and tasks).
-- Run in Supabase -> SQL Editor.
--   PASS = "Success. No rows returned."
--   FAIL = a red error that starts with "FAIL:" (nothing is saved either way).

do $$
declare
  uid_a   uuid := '00000000-0000-0000-0000-00000000000a';
  uid_b   uuid := '00000000-0000-0000-0000-00000000000b';
  proj_a  uuid;
  n       int;
begin
  -- Setup, as the admin: two throwaway users.
  insert into auth.users (id, email)
  values (uid_a, 'user-a@test.local'), (uid_b, 'user-b@test.local');

  -- ===== Act as user A =====
  set local role authenticated;
  perform set_config('request.jwt.claims',
    json_build_object('sub', uid_a, 'role', 'authenticated')::text, true);

  insert into public.projects (title) values ('A private project') returning id into proj_a;
  insert into public.tasks (project_id, title) values (proj_a, 'A private task');

  select count(*) into n from public.projects;
  if n <> 1 then raise exception 'FAIL: user A should see 1 project, saw %', n; end if;

  -- ===== Act as user B =====
  perform set_config('request.jwt.claims',
    json_build_object('sub', uid_b, 'role', 'authenticated')::text, true);

  select count(*) into n from public.projects;
  if n <> 0 then raise exception 'FAIL: user B can read % of A''s projects', n; end if;

  select count(*) into n from public.tasks;
  if n <> 0 then raise exception 'FAIL: user B can read % of A''s tasks', n; end if;

  update public.projects set title = 'hacked' where id = proj_a;
  get diagnostics n = row_count;
  if n <> 0 then raise exception 'FAIL: user B updated A''s project'; end if;

  delete from public.projects where id = proj_a;
  get diagnostics n = row_count;
  if n <> 0 then raise exception 'FAIL: user B deleted A''s project'; end if;

  begin
    insert into public.projects (user_id, title) values (uid_a, 'forged by B');
    raise exception 'FAIL: user B created a project owned by A';
  exception when insufficient_privilege then null;
  end;

  begin
    insert into public.tasks (project_id, title) values (proj_a, 'forged task');
    raise exception 'FAIL: user B created a task inside A''s project';
  exception when insufficient_privilege then null;
  end;

  -- ===== Back to user A: nothing was changed =====
  perform set_config('request.jwt.claims',
    json_build_object('sub', uid_a, 'role', 'authenticated')::text, true);

  select count(*) into n from public.projects where id = proj_a and title = 'A private project';
  if n <> 1 then raise exception 'FAIL: A''s project was changed or removed'; end if;

  select count(*) into n from public.tasks where project_id = proj_a;
  if n <> 1 then raise exception 'FAIL: A''s task was changed or removed'; end if;

  -- Clean up, as the admin (deleting the users also deletes their rows).
  reset role;
  delete from auth.users where id in (uid_a, uid_b);
end $$;