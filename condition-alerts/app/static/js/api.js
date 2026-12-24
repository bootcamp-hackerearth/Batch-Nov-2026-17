export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export async function apiFetch(path, { method = "GET", data, signal } = {}) {
  const options = { method, signal, cache: "no-store", headers: { Accept: "application/json" } };
  if (data !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(data);
  }
  let response;
  try {
    response = await fetch(`/api${path}`, options);
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new ApiError("Cannot reach the API. Check that the application is running and try again.");
  }
  const result = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(result?.error?.message || `Request failed (HTTP ${response.status}).`, response.status);
  }
  if (result === null) throw new ApiError("The API returned an unreadable response.");
  return result;
}

export const get = (path, signal) => apiFetch(path, { signal });