export function readSession(storage: Storage) {
  const raw = storage.getItem("session");
  if (!raw) {
    return null;
  }
  return JSON.parse(raw);
}

