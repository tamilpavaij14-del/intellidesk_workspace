-- Story 1.3.3: who may do what.

		-- projects
		drop policy if exists "projects: read own" on public.projects;
		create policy "projects: read own" on public.projects
		  for select to authenticated
		  using (user_id = (select auth.uid()));

		drop policy if exists "projects: create own" on public.projects;
		create policy "projects: create own" on public.projects
		  for insert to authenticated
		  with check (user_id = (select auth.uid()));

		drop policy if exists "projects: update own" on public.projects;
		create policy "projects: update own" on public.projects
		  for update to authenticated
		  using (user_id = (select auth.uid()))
		  with check (user_id = (select auth.uid()));

		drop policy if exists "projects: delete own" on public.projects;
		create policy "projects: delete own" on public.projects
		  for delete to authenticated
		  using (user_id = (select auth.uid()));

		-- tasks (a task may only be written into a project that the same user owns)
		drop policy if exists "tasks: read own" on public.tasks;
		create policy "tasks: read own" on public.tasks
		  for select to authenticated
		  using (user_id = (select auth.uid()));

		drop policy if exists "tasks: create in own project" on public.tasks;
		create policy "tasks: create in own project" on public.tasks
		  for insert to authenticated
		  with check (
			user_id = (select auth.uid())
			and exists (
			  select 1 from public.projects p
			  where p.id = tasks.project_id and p.user_id = (select auth.uid())
			)
		  );

		drop policy if exists "tasks: update own" on public.tasks;
		create policy "tasks: update own" on public.tasks
		  for update to authenticated
		  using (user_id = (select auth.uid()))
		  with check (
			user_id = (select auth.uid())
			and exists (
			  select 1 from public.projects p
			  where p.id = tasks.project_id and p.user_id = (select auth.uid())
			)
		  );

		drop policy if exists "tasks: delete own" on public.tasks;
		create policy "tasks: delete own" on public.tasks
		  for delete to authenticated
		  using (user_id = (select auth.uid()))