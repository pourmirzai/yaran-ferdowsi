import assert from "node:assert/strict";

assert.notEqual("ميوه".normalize("NFC"), "میوه".normalize("NFC"));
assert.equal(/\d/.test("۱"), false);
assert.equal(/\p{Nd}/u.test("۱"), true);
const date = new Intl.DateTimeFormat("fa-IR", {
  calendar: "persian",
  timeZone: "Asia/Tehran",
  year: "numeric", month: "numeric", day: "numeric",
});
assert.equal(date.resolvedOptions().calendar, "persian");
assert.equal(date.resolvedOptions().timeZone, "Asia/Tehran");
const parts = Object.fromEntries(date.formatToParts(new Date("2025-03-20T12:00:00Z"))
  .filter(part => ["year", "month", "day"].includes(part.type))
  .map(part => [part.type, part.value]));
assert.deepEqual(parts, {year: "۱۴۰۳", month: "۱۲", day: "۳۰"});
console.log("Intl and normalization checks passed");
