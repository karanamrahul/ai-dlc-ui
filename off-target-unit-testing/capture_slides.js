/** Optional Hark HTML screenshots only. Never overwrite Unit-Factory-Architecture.pptx. */
** Optional: capture Hark HTML screenshots. Does NOT overwrite Unit-Factory-Architecture.pptx. */
/** Optional: capture Hark HTML screenshots. Does NOT overwrite Unit-Factory-Architecture.pptx. */
/** Optional: capture Hark HTML screenshots. Does NOT overwrite Unit-Factory-Architecture.pptx. */
/** Optional: capture Hark HTML screenshots. Does NOT overwrite Unit-Factory-Architecture.pptx. */
/** Optional: capture Hark HTML screenshots. Does NOT overwrite Unit-Factory-Architecture.pptx. */
const { pathToFileURL } = require("url");

let puppeteer;
try {
  puppeteer = require("puppeteer-core");
} catch {
  puppeteer = require("/tmp/node_modules/puppeteer-core");
}

const ROOT = __dirname;
const OUT = path.join(ROOT, "slides-export");
fs.mkdirSync(OUT, { recursive: true });
const mime = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".png": "image/png" };

const server = http.createServer((req, res) => {
  const rel = decodeURIComponent((req.url || "/").split("?")[0]).replace(/^\//, "") || "Unit-Factory-Explained.html";
  const fp = path.join(ROOT, rel);
  if (!fp.startsWith(ROOT) || !fs.existsSync(fp)) { res.writeHead(404); res.end("missing"); return; }
  res.writeHead(200, { "Content-Type": mime[path.extname(fp)] || "application/octet-stream" });
  res.end(fs.readFileSync(fp));
});

(async () => {
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  const port = server.address().port;
  const URL = `http://127.0.0.1:${port}/Unit-Factory-Explained.html`;
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME || "/usr/bin/google-chrome",
    headless: "new",
    args: ["--no-sandbox", "--disable-gpu", "--hide-scrollbars"],
    defaultViewport: { width: 1440, height: 900, deviceScaleFactor: 2 },
  });
  const page = await browser.newPage();
  await page.goto(URL, { waitUntil: "domcontentloaded", timeout: 60000 });
  await page.evaluate(() => document.documentElement.setAttribute("data-theme", "light"));
  await new Promise((r) => setTimeout(r, 600));
  async function showPanel(id) {
    const tab = await page.$(`[aria-controls="${id}"]`);
    if (tab) { await tab.click(); await new Promise((r) => setTimeout(r, 250)); }
  }
  const shots = [
    { name: "00-viewport", full: true },
    { name: "01-hero", sel: ".hero" },
    { name: "02-idea", sel: "#idea" },
    { name: "03-stack", sel: "#layers" },
    { name: "04-stages", sel: "#stages" },
    { name: "05-factory", sel: "#factory" },
    { name: "06-live-srng", sel: "#s-srng", panel: "s-srng" },
    { name: "07-live-nss", sel: "#s-nss", panel: "s-nss" },
    { name: "08-sil", sel: "#s-sil", panel: "s-sil" },
    { name: "09-scenarios", sel: "#scenarios" },
    { name: "10-start", sel: "#start" },
  ];
  for (const s of shots) {
    if (s.panel) await showPanel(s.panel);
    if (s.full) {
      await page.evaluate(() => window.scrollTo(0, 0));
      await new Promise((r) => setTimeout(r, 150));
      await page.screenshot({ path: path.join(OUT, s.name + ".png") });
      console.log("viewport", s.name); continue;
    }
    const el = await page.$(s.sel);
    if (!el) { console.log("missing", s.sel); continue; }
    await el.scrollIntoView();
    await new Promise((r) => setTimeout(r, 120));
    await el.screenshot({ path: path.join(OUT, s.name + ".png") });
    console.log("shot", s.name);
  }
  await browser.close();
  server.close();
  console.log("done →", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
