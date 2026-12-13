const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";


async function toError(res) {
  let message = `Request failed: ${res.status} ${res.statusText}`;
  try {
    const body = await res.json();
    if (typeof body.detail === "string") message = body.detail;
  } catch {
  }
  const err = new Error(message);
  err.status = res.status;
  return err;
}


export async function apiGet(path, params = {}) {
  const url = new URL(path, API_URL);

  for (const [key, value] of Object.entries(params)) {
    if (value !== "" && value !== null && value !== undefined) {
      url.searchParams.set(key, value);
    }
  }

  const res = await fetch(url);
  if (!res.ok) throw await toError(res);  
  return res.json();
}

export async function apiPost(path, body = null) {
  const res = await fetch(new URL(path, API_URL), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body === null ? undefined : JSON.stringify(body),
  });

  if (!res.ok) throw await toError(res);
  return res.json();
}