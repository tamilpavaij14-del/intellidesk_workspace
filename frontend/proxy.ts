import { createServerClient } from "@supabase/ssr";
		import { NextResponse, type NextRequest } from "next/server";

		const PROTECTED_PATHS = ["/dashboard", "/project"];

		export async function proxy(request: NextRequest) {
		  let response = NextResponse.next({ request });

		  const supabase = createServerClient(
			process.env.NEXT_PUBLIC_SUPABASE_URL!,
			process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
			{
			  cookies: {
				getAll() {
				  return request.cookies.getAll();
				},
				setAll(cookiesToSet) {
				  cookiesToSet.forEach(({ name, value }) => request.cookies.set(name, value));
				  response = NextResponse.next({ request });
				  cookiesToSet.forEach(({ name, value, options }) =>
					response.cookies.set(name, value, options)
				  );
				},
			  },
			}
		  );

		  const { data: { user } } = await supabase.auth.getUser();

		  const isProtected = PROTECTED_PATHS.some((path) => request.nextUrl.pathname.startsWith(path));
		  if (!user && isProtected) {
			const url = request.nextUrl.clone();
			url.pathname = "/login";
			return NextResponse.redirect(url);
		  }

		  return response;
		}

		export const config = {
		  matcher: ["/dashboard/:path*", "/project/:path*"],
		};