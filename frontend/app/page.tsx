"use client";

		import { createClient } from "@/utils/supabase/client";

		export default function LoginPage() {
		  const supabase = createClient();

		  async function signInWithGoogle() {
			await supabase.auth.signInWithOAuth({
			  provider: "google",
			  options: { redirectTo: `${location.origin}/auth/callback` },
			});
		  }

		  return (
			<main style={{ padding: 32 }}>
			  <h1>Sign in to IntelliDesk</h1>
			  <button onClick={signInWithGoogle} style={{ padding: 10 }}>
				Sign in with Google
			  </button>
			</main>
		  );
		}