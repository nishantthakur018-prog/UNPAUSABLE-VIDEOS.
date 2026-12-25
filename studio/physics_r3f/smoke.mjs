import { createRequire } from "module"; const { chromium } = createRequire(import.meta.url)("playwright");
import path from "path";
const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const p = await b.newPage({ viewport: { width: 540, height: 960 } });
p.on("pageerror", e => console.log("PAGE ERROR", e.message));
await p.goto("file://" + path.resolve("index.html"));
const ys = [];
for (let i = 0; i < 6; i++) { await p.waitForTimeout(500); ys.push(await p.evaluate(() => window.__ballY)); }
console.log("ball y over 3 s:", ys.map(v => v?.toFixed(2)).join(" "));
await p.screenshot({ path: "smoke.png" });
await b.close();
