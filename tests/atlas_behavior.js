/* Browser behavior regression tests for the offline atlas.
 * Run: node tests/atlas_behavior.js
 * Uses the system Edge/Chrome when available, otherwise Playwright Chromium.
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const root = path.resolve(__dirname, "..");
const base = "file:///" + path.join(root, "feature-flags").replace(/\\/g, "/") + "/";
const executable = [
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
].find(fs.existsSync);

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

(async () => {
  const browser = await chromium.launch({ headless: true, ...(executable ? { executablePath: executable } : {}) });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const errors = [];
  const external = [];
  page.on("pageerror", error => errors.push(error.message));
  await page.route(/^https?:\/\//, route => { external.push(route.request().url()); return route.abort(); });

  await page.goto(base + "index.html");
  assert((await page.locator("h1").first().textContent()).includes("推理链路"), "home did not render");
  await page.locator(".hero-search").click();
  await page.locator("[data-search-input]").fill("显存 量化");
  assert(await page.locator(".search-result").count() > 0, "multi-keyword search returned no results");
  await page.locator("[data-search-input]").fill("--async-scheduling");
  assert((await page.locator(".search-result").first().textContent()).includes("async-scheduling"), "leading -- search failed");
  await page.locator("[data-search-input]").fill("版本矩阵");
  assert(await page.locator(".search-result").count() > 0, "version matrix is not searchable");
  await page.locator("[data-search-input]").fill("offload-backend");
  const href = await page.locator(".search-result").first().getAttribute("href");
  assert(href.includes("#arg-offload-backend"), "engine result does not target its row");
  await page.keyboard.press("Escape");

  await page.goto(base + "flags/index.html");
  assert(await page.locator(".flag-row").count() === 74, "flag count changed unexpectedly");
  await page.locator("[data-status-filter]").selectOption("removed");
  assert(await page.locator(".flag-row:visible").count() === 15, "removed filter mismatch");
  await page.locator("[data-status-filter]").selectOption("derived");
  assert(await page.locator(".flag-row:visible").count() === 2, "derived filter mismatch");

  await page.goto(base + "engine-args/index.html#arg-offload-backend");
  assert(await page.locator("#arg-offload-backend").count() === 1, "engine row anchor missing");
  assert(await page.locator("[data-search-row]").count() === 111, "engine arg count changed unexpectedly");
  await page.locator("[data-table-filter]").fill("offload-backend");
  assert(await page.locator("[data-search-row]:visible").count() === 1, "engine table filter failed");
  await page.locator("[data-table-filter]").fill("no-such-argument-xyz");
  assert(await page.locator(".table-empty").isVisible(), "empty filter state missing");

  await page.goto(base + "topics/kv-reuse-pooling.html");
  await page.locator('[data-demo="kvpp"] [data-demo-next]').click();
  await page.locator('[data-demo="kvpp"] [data-demo-next]').click();
  assert((await page.locator('[data-demo="kvpp"] [data-demo-step]').textContent()) === "3 / 4", "KVPP demo did not advance");
  await page.locator('[data-demo="kvpp"] [data-demo-next]').click();
  assert((await page.locator('[data-demo="kvpp"] [data-demo-text]').textContent()).includes("不等于恢复全复制"), "KVPP PCP explanation regressed");

  await page.goto(base + "topics/pd-parallelism.html");
  await page.locator("[data-pd-role]").selectOption("D");
  await page.locator("[data-pd-goal]").selectOption("recompute");
  assert((await page.locator("[data-pd-result]").textContent()).includes("可评估"), "YAML-driven PD checker failed");

  await page.goto(base + "guide/acceptance.html");
  await page.locator("#metric-run").click();
  assert((await page.locator("#metric-output").textContent()).includes("20.00"), "metric calculator baseline incorrect");
  await page.locator("#metric-ttft").fill("");
  await page.locator("#metric-run").click();
  assert((await page.locator("#metric-output").textContent()).includes("不能留空"), "empty TTFT was accepted");
  await page.locator("#metric-ttft").fill("200");
  await page.locator("#metric-run").click();
  assert((await page.locator("#metric-output").textContent()).includes("严格递增"), "invalid event order was accepted");

  await page.goto(base + "guide/config-entry-points.html");
  assert((await page.locator("body").textContent()).includes("deepseek-ai/DeepSeek-V3"), "compatible model example missing");
  await page.goto(base + "guide/version-selection.html");
  assert(!(await page.locator("body").textContent()).includes(":white_check_mark:"), "raw emoji shortcode remains");
  await page.goto(base + "flags/runtime-config.html");
  assert((await page.locator("th").allTextContents()).includes("配置键"), "runtime config overview table missing");

  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(base + "index.html");
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), "mobile horizontal overflow");
  assert(await page.locator("[data-sidebar]").getAttribute("inert") !== null, "closed mobile sidebar is focusable");
  await page.locator("[data-nav-toggle]").click();
  assert(await page.locator("[data-sidebar]").getAttribute("inert") === null, "open mobile sidebar remains inert");
  await page.keyboard.press("Escape");
  assert(await page.locator("[data-sidebar]").getAttribute("inert") !== null, "Escape did not close sidebar");

  assert(external.length === 0, `unexpected external requests: ${external.join(", ")}`);
  assert(errors.length === 0, `browser errors: ${errors.join("; ")}`);
  await browser.close();
  console.log("ATLAS BROWSER CHECKS OK: search, filters, demos, PD YAML rules, calculator, mobile, offline and zero JS errors");
})().catch(error => {
  console.error(error);
  process.exit(1);
});
