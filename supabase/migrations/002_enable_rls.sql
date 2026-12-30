-- Story 1.3.2: turn row level security on. With RLS on and no policy, nobody can read or write.

		alter table public.projects enable row level security;
		alter table public.tasks    enable row level security;

		-- The role used by signed-in users may use the tables. RLS (next file) decides which rows.
		grant select, insert, update, delete on public.projects to authenticated;
		grant select, insert, update, delete on public.tasks    to authenticated;