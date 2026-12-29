"use client";

		import { useRouter } from "next/navigation";
		import { createClient } from "@/utils/supabase/client";

		export default function SignOutButton() {
		  const router = useRouter();

		  async function signOut() {
			await createClient().auth.signOut();
			router.push("/login");
			router.refresh();
		  }

		  return <button onClick={signOut}>Sign out</button>;
		}