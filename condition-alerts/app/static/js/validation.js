export function normalizeReason(reason) {
  if (typeof reason !== "string") return "";
  return reason.replace(/^[\p{White_Space}\u001c-\u001f]+|[\p{White_Space}\u001c-\u001f]+$/gu, "");
}

export function validateReason(reason) {
  const length = [...normalizeReason(reason)].length;
  return length >= 1 && length <= 200 ? "" : "Reason must contain 1 to 200 characters";
}

export function isValidDateTime(value) {
  if (typeof value !== "string" ||
      !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,3})?)?$/.test(value) ||
      value.startsWith("0000")) {
    return false;
  }
  const date = new Date(value + "Z");
  return Number.isFinite(date.getTime()) &&
    date.toISOString().slice(0, 16) === value.slice(0, 16);
}

export function validateDateRange({ from, to }) {
  if (!isValidDateTime(from) || !isValidDateTime(to)) {
    return "Expected ISO datetime";
  }
  if (Date.parse(from + "Z") > Date.parse(to + "Z")) {
    return "from must not be after to";
  }
  return "";
}
