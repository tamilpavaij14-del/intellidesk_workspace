"use server";

		import { revalidatePath } from "next/cache";
		import { createClient } from "@/utils/supabase/server";

		export async function createProject(formData: FormData) {
		  const title = String(formData.get("title") ?? "").trim();
		  const description = String(formData.get("description") ?? "").trim();
		  if (title.length < 1 || title.length > 100) return;

		  const supabase = await createClient();
		  const { error } = await supabase
			.from("projects")
			.insert({ title, description: description || null });
		  if (error) throw new Error("Could not create the project.");

		  revalidatePath("/dashboard");
		}

		export async function deleteProject(formData: FormData) {
		  const id = String(formData.get("id") ?? "");
		  if (!id) return;

		  const supabase = await createClient();
		  const { error } = await supabase.from("projects").delete().eq("id", id);
		  if (error) throw new Error("Could not delete the project.");

		  revalidatePath("/dashboard");
		}