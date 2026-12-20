const base = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
export async function api<T>(
  path: string,
  body?: unknown,
  method?: string,
): Promise<T> {
  let token = localStorage.getItem("sahayak.workspace");
  if (!token) {
    token = Array.from(crypto.getRandomValues(new Uint8Array(32)), (b) =>
      b.toString(16).padStart(2, "0"),
    ).join("");
    localStorage.setItem("sahayak.workspace", token);
  }
  const form = body instanceof FormData;
  const r = await fetch(base + path, {
    method: method ?? (body ? "POST" : "GET"),
    headers: {
      Authorization: "Bearer " + token,
      ...(body && !form ? { "Content-Type": "application/json" } : {}),
    },
    body: form ? body : JSON.stringify(body),
    signal: AbortSignal.timeout(240000),
    cache: "no-store",
  });
  if (!r.ok) {
    const e = await r.json().catch(() => null);
    throw Error(e?.error?.message || "Request failed. Please retry.");
  }
  return path.endsWith("/pdf") ? ((await r.blob()) as T) : r.json();
}
