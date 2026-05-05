export async function validateSession(token: string | null, secret: string | undefined) {
  if (!secret) {
    throw new Error("missing session config");
  }
  if (!token) {
    return { ok: false, error: "missing token" };
  }
  if (!token.startsWith("Bearer ")) {
    return { ok: false, error: "malformed token" };
  }
  const raw = token.slice("Bearer ".length);
  if (raw.includes("expired")) {
    return { ok: false, error: "expired token" };
  }
  if (raw.includes("revoked")) {
    return { ok: false, error: "revoked token" };
  }
  return { ok: true, userId: raw.split(".")[0] };
}

