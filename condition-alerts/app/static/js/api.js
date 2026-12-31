export async function get(path, signal) {
  if (path !== "/assets") {
    throw new Error("No dummy data available for this page.");
  }

  const url = new URL("../data/assets.json", import.meta.url);
  const response = await fetch(url, { signal, cache: "no-store" });
  if (!response.ok) {
    throw new Error("Could not load asset data.");
  }

  const rows = await response.json();
  if (!Array.isArray(rows)) {
    throw new Error("Invalid asset data.");
  }
  return rows;
}
