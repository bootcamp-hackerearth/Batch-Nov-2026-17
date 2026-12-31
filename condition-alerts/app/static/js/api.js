const files = {
  "/assets": "../data/assets.json",
  "/alerts": "../data/alerts.json"
};

export async function get(path, signal) {
  const [resource, query] = path.split("?");
  const file = files[resource];
  if (!file) {
    throw new Error("No dummy data available for this page.");
  }

  const url = new URL(file, import.meta.url);
  const params = new URLSearchParams(query);
  url.search = params.toString();

  const response = await fetch(url, { signal, cache: "no-store" });
  if (!response.ok) {
    throw new Error("Could not load dummy data.");
  }

  const rows = await response.json();
  if (!Array.isArray(rows)) {
    throw new Error("Invalid dummy data.");
  }

  if (resource === "/alerts") {
    const status = params.get("status") || "open";
    return rows.filter(alert => alert.status === status);
  }

  return rows;
}
