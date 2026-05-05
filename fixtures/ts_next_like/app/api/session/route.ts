import { validateSession } from "../../../lib/session";

export async function GET(request: Request) {
  const token = request.headers.get("authorization");
  const result = await validateSession(token, process.env.SESSION_SECRET);
  if (!result.ok) {
    return Response.json({ error: result.error }, { status: 401 });
  }
  return Response.json({ userId: result.userId });
}

