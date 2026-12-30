import Link from "next/link";
import { notFound } from "next/navigation";
import ChatBox from "@/components/chat-box";
import { createClient } from "@/utils/supabase/server";

export default async function ProjectPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const supabase = await createClient();

  // Row level security means a project that is not yours comes back empty, so it 404s.
  const { data: project } = await supabase
    .from("projects")
    .select("id, title, description")
    .eq("id", id)
    .maybeSingle();
  if (!project) notFound();

  return (
    <main style={{ padding: 32, maxWidth: 720, margin: "0 auto" }}>
      <p><Link href="/dashboard">&larr; All projects</Link></p>
      <h1 style={{ marginBottom: 4 }}>{project.title}</h1>
      {project.description && <p style={{ marginTop: 0 }}>{project.description}</p>}

      <h2>Ask a question</h2>
      <ChatBox />
    </main>
  );
}