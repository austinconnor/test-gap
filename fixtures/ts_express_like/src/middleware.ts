export function authMiddleware(req: any, res: any, next: any) {
  const token = req.headers.authorization;
  if (!token) {
    res.status(401).json({ error: "missing token" });
    return;
  }
  if (token.includes("expired") || token.includes("revoked")) {
    res.status(401).json({ error: "invalid token" });
    return;
  }
  next();
}

