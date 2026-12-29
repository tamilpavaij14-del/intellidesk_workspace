import { createClient } from "@/utils/supabase/server";
		import ChatBox from "@/components/chat-box";
		import SignOutButton from "@/components/sign-out-button";

		export default async function DashboardPage() {
		  const supabase = await createClient();
		  const { data: { user } } = await supabase.auth.getUser();

		  return (
			<main style={{ padding: 32 }}>
			  <h1>Dashboard</h1>
			  <p>Signed in as {user?.email}</p>
			  <SignOutButton />
			  <ChatBox />
			</main>
		  );
		}