import { normalizeReason, validateReason } from "./validation.js";

const files = {
  "/assets": "../data/assets.json",
  "/alerts": "../data/alerts.json",
  "/report/detection": "../data/detection.json",
  "/health/sensors": "../data/sensors.json",
  "/work-orders": "../data/work_orders.json"
};

const storageKey = "mfg-cp-05-demo-reviews";
const criticality = {
  "A-101": "A", "A-102": "B", "A-103": "C",
  "A-201": "A", "A-202": "B", "A-203": "C"
};
const orderTerms = {
  A: { priority: "P1", hours: 24 },
  B: { priority: "P2", hours: 72 },
  C: { priority: "P3", hours: 168 }
};

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

function readReviews() {
  const reviews = JSON.parse(localStorage.getItem(storageKey) || "[]");
  if (!Array.isArray(reviews)) {
    throw new Error("Invalid saved demo data.");
  }
  return reviews;
}

async function loadData(resource, params = new URLSearchParams(), signal) {
  const file = files[resource];
  if (!file) throw new Error("No dummy data available for this page.");

  const url = new URL(file, import.meta.url);
  url.search = params.toString();
  const response = await fetch(url, { signal, cache: "no-store" });
  if (!response.ok) throw new Error("Could not load dummy data.");

  const data = await response.json();
  if (resource === "/report/detection") {
    if (!data || !Number.isInteger(data.failures) || !Number.isInteger(data.detected) ||
        data.failures < 0 || data.detected < 0 || data.detected > data.failures ||
        !Number.isFinite(data.alerts_per_asset_per_week) || data.alerts_per_asset_per_week < 0) {
      throw new Error("Invalid detection summary.");
    }
  } else if (!Array.isArray(data)) {
    throw new Error("Invalid dummy data.");
  }
  return data;
}

function applyReviews(alerts, reviews) {
  return alerts.map(alert => {
    const review = reviews.find(row => row.alert_id === alert.alert_id);
    return review ? { ...alert, ...review } : alert;
  });
}

export async function get(path, signal) {
  const [resource, query] = path.split("?");
  const params = new URLSearchParams(query);
  const rows = await loadData(resource, params, signal);
  if (resource === "/report/detection" || resource === "/health/sensors") return rows;

  const reviews = readReviews();

  if (resource === "/alerts") {
    const status = params.get("status") || "open";
    return applyReviews(rows, reviews).filter(alert => alert.status === status);
  }

  if (resource === "/work-orders") {
    const alerts = await loadData("/alerts", new URLSearchParams(), signal);
    const newOrders = reviews.filter(review => review.status === "confirmed")
      .map(review => ({
        work_order_id: review.work_order_id,
        alert_id: review.alert_id,
        asset_id: review.asset_id,
        priority: review.priority,
        created_at: review.created_at,
        due_by: review.due_by,
        status: "open"
      }));

    return [...rows, ...newOrders]
      .sort((a, b) => a.work_order_id - b.work_order_id)
      .map(order => {
        const alert = alerts.find(row => row.alert_id === order.alert_id);
        if (!alert) throw new Error("Work order alert not found.");
        return {
          ...order,
          indicator: alert.indicator,
          first_reading_time: alert.first_reading_time
        };
      });
  }

  if (resource === "/assets" && reviews.length) {
    const alerts = await loadData("/alerts", new URLSearchParams(), signal);
    const openAssets = new Set(applyReviews(alerts, reviews)
      .filter(alert => alert.status === "open")
      .map(alert => alert.asset_id));
    return rows.map(asset => ({
      ...asset,
      health: asset.health === "silent" ? "silent" : openAssets.has(asset.asset_id) ? "watch" : "ok"
    }));
  }

  return rows;
}

function utcTime(date) {
  return date.toISOString().slice(0, 19).replace("T", " ");
}

export async function post(path, data = {}) {
  const match = path.match(/^\/alerts\/(\d+)\/(confirm|false-alarm)$/);
  if (!match) throw new ApiError("Unknown demo action.", 404);

  const initialAlerts = await loadData("/alerts");
  const reviews = readReviews();
  const alerts = applyReviews(initialAlerts, reviews);
  const alert = alerts.find(row => row.alert_id === Number(match[1]));

  if (!alert) throw new ApiError("Unknown alert.", 404);
  if (alert.status !== "open") {
    throw new ApiError("Alert has already been reviewed.", 409);
  }

  if (match[2] === "false-alarm") {
    const reason = normalizeReason(data?.reason);
    const problem = validateReason(reason);
    if (problem) throw new ApiError(problem, 422);

    reviews.push({
      alert_id: alert.alert_id,
      asset_id: alert.asset_id,
      status: "false_alarm",
      work_order_id: null,
      false_alarm_reason: reason
    });
    localStorage.setItem(storageKey, JSON.stringify(reviews));
    return { status: "false_alarm" };
  }

  const terms = orderTerms[criticality[alert.asset_id]];
  if (!terms) throw new Error("Unknown asset criticality.");

  const now = new Date();
  const due = new Date(now.getTime() + terms.hours * 60 * 60 * 1000);
  const orderId = Math.max(0, ...alerts.map(row => row.work_order_id || 0)) + 1;
  const result = {
    work_order_id: orderId,
    priority: terms.priority,
    due_by: utcTime(due)
  };

  reviews.push({
    alert_id: alert.alert_id,
    asset_id: alert.asset_id,
    status: "confirmed",
    false_alarm_reason: null,
    created_at: utcTime(now),
    ...result
  });
  localStorage.setItem(storageKey, JSON.stringify(reviews));
  return result;
}
