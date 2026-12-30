-- Story 1.3: core tables. Run in Supabase -> SQL Editor.
		create table if not exists public.projects (
		  id          uuid primary key default gen_random_uuid(),
		  user_id     uuid not null default auth.uid() references auth.users (id) on delete cascade,
		  title       text not null check (char_length(title) between 1 and 100),
		  description text,
		  created_at  timestamptz not null default now()
		);
		create index if not exists projects_user_id_idx on public.projects (user_id);

		create table if not exists public.tasks (
		  id          uuid primary key default gen_random_uuid(),
		  user_id     uuid not null default auth.uid() references auth.users (id) on delete cascade,
		  project_id  uuid not null references public.projects (id) on delete cascade,
		  title       text not null check (char_length(title) between 1 and 200),
		  status      text not null default 'todo' check (status in ('todo', 'in_progress', 'done')),
		  created_at  timestamptz not null default now()
		);
		create index if not exists tasks_user_id_idx    on public.tasks (user_id);
		create index if not exists tasks_project_id_idx on public.tasks (project_id);
