export async function deleteFileController(req: any, res: any, fsClient: any) {
  if (!req.user?.canDelete) {
    res.status(403).json({ error: "permission denied" });
    return;
  }
  await fsClient.delete(req.body.path);
  res.status(204).send();
}

