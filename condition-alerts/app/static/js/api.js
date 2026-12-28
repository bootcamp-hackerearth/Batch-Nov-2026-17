export class ApiError extends Error {
  constructor(message, status, uncertain = false) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.uncertain = uncertain;
  }
}

export async function apiFetch(path, { method = "GET", data, signal } = {}) {
  const options = { method, signal, cache: "no-store", headers: { Accept: "application/json" } };
  if (data !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(data);
  }
  const isWrite = method !== "GET";
  const caution = " The server may have completed the action; check the current records before retrying.";
  let response;
  try {
    response = await fetch(`/api${path}`, options);
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new ApiError("Cannot reach the API." + (isWrite ? caution : " Check that the application is running and try again."), undefined, isWrite);
  }
  const result = await response.json().catch(() => null);
  if (!response.ok) {
    const uncertain = isWrite && response.status >= 500;
    const message = result?.error?.message || `Request failed (HTTP ${response.status}).`;
    throw new ApiError(message + (uncertain ? caution : ""), response.status, uncertain);
  }
  if (result === null) throw new ApiError("The API returned an unreadable response." + (isWrite ? caution : ""), undefined, isWrite);
  return result;
}

export const get = (path, signal) => apiFetch(path, { signal });
export const post = (path, data) => apiFetch(path, { method: "POST", data });

