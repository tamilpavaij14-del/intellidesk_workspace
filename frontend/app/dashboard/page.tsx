import Link from "next/link";
import SignOutButton from "@/components/sign-out-button";
import { createClient } from "@/utils/supabase/server";
import { createProject, deleteProject } from "./actions";

export default async function DashboardPage() {
  const supabase = await createClient();
  const { data: { user } } = await supabase.auth.getUser();
  const { data: projects, error } = await supabase
    .from("projects")
    .select("id, title, description, created_at")
    .order("created_at", { ascending: false });

  return (
    <main style={{ padding: 32, maxWidth: 960, margin: "0 auto" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
        <div>
          <h1 style={{ margin: 0 }}>Your projects</h1>
          <p style={{ margin: "4px 0 0", opacity: 0.7 }}>Signed in as {user?.email}</p>
        </div>
        <SignOutButton />
      </header>

      <form action={createProject} style={{ display: "flex", flexWrap: "wrap", gap: 8, margin: "24px 0" }}>
        <input name="title" placeholder="Project name" required maxLength={100} style={{ padding: 8, flex: "1 1 200px" }} />
        <input name="description" placeholder="Description (optional)" style={{ padding: 8, flex: "2 1 260px" }} />
        <button type="submit" style={{ padding: "8px 16px" }}>Create project</button>
      </form>

      {error && <p role="alert">Could not load your projects. Please refresh the page.</p>}
      {!error && projects?.length === 0 && <p>No projects yet. Create your first one above.</p>}

      <ul style={{ listStyle: "none", padding: 0, display: "grid", gap: 16, gridTemplateColumns: "repeat(auto-fill, minmax(240px, 1fr))" }}>
        {projects?.map((project) => (
          <li key={project.id} style={{ border: "1px solid #ccc", borderRadius: 8, padding: 16 }}>
            <h2 style={{ margin: "0 0 8px", fontSize: 18 }}>{project.title}</h2>
            {project.description && <p style={{ margin: "0 0 8px" }}>{project.description}</p>}
            <small style={{ opacity: 0.7 }}>{new Date(project.created_at).toLocaleDateString()}</small>
            <div style={{ display: "flex", gap: 8, marginTop: 12, alignItems: "center" }}>
              <Link href={`/project/${project.id}`}>Open</Link>
              <form action={deleteProject}>
                <input type="hidden" name="id" value={project.id} />
                <button type="submit">Delete</button>
              </form>
            </div>
          </li>
        ))}
      </ul>
    </main>
  );
}