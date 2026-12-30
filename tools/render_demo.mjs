// Exporta site/demo.html a video: site/demo.mp4 y site/demo-poster.jpg.
// Uso: node tools/render_demo.mjs      (necesita Edge y ffmpeg; sin dependencias de npm)
import { spawn, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync, copyFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const FPS = 30, SECONDS = 28, POSTER_AT = 7.6, PORT = 9333;
const edge = ["C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
              "C:/Program Files/Microsoft/Edge/Application/msedge.exe"].find(existsSync);
if (!edge) throw new Error("No se encontro Microsoft Edge");

const work = mkdtempSync(join(tmpdir(), "nfc-demo-"));
const frames = join(work, "frames"); mkdirSync(frames);
const page = pathToFileURL(join(root, "site", "demo.html")).href + "?capture=1";
const browser = spawn(edge, ["--headless=new", "--disable-gpu", "--hide-scrollbars", `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${join(work, "profile")}`, "--window-size=1280,720", page], { stdio: "ignore" });

try {
  let target;
  for (let i = 0; i < 50 && !target; i++) {
    await new Promise(r => setTimeout(r, 200));
    try { target = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find(t => t.type === "page"); } catch {}
  }
  if (!target) throw new Error("Edge no respondio");
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((ok, bad) => { ws.onopen = ok; ws.onerror = bad; });
  let id = 0; const waiting = new Map();
  ws.onmessage = ev => { const m = JSON.parse(ev.data); if (waiting.has(m.id)) { waiting.get(m.id)(m.result); waiting.delete(m.id); } };
  const send = (method, params = {}) => new Promise(ok => { waiting.set(++id, ok); ws.send(JSON.stringify({ id, method, params })); });

  await send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 720, deviceScaleFactor: 1.5, mobile: false });
  await new Promise(r => setTimeout(r, 600));
  await send("Runtime.evaluate", { awaitPromise: true, expression: "document.fonts.load('700 40px \\'Bricolage Grotesque\\'').then(()=>document.fonts.ready).then(()=>1)" });
  const shot = async (t, file) => {
    await send("Runtime.evaluate", { awaitPromise: true,
      expression: `window.dispatchEvent(new Event('resize'));window.seek(${t});new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))` });
    const { data } = await send("Page.captureScreenshot", { format: "jpeg", quality: 93 });
    writeFileSync(file, Buffer.from(data, "base64"));
  };
  const total = FPS * SECONDS;
  for (let f = 0; f < total; f++) {
    await shot(f / FPS, join(frames, `f${String(f).padStart(4, "0")}.jpg`));
    if (f % 120 === 0) console.log(`cuadro ${f}/${total}`);
  }
  await shot(POSTER_AT, join(work, "poster.jpg"));
  ws.close();
  const out = join(root, "site", "demo.mp4");
  const r = spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", join(frames, "f%04d.jpg"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "slow", "-movflags", "+faststart", out], { stdio: "inherit" });
  if (r.status !== 0) throw new Error("ffmpeg fallo");
  copyFileSync(join(work, "poster.jpg"), join(root, "site", "demo-poster.jpg"));
  console.log("listo:", out);
} finally {
  browser.kill();
  await new Promise(r => setTimeout(r, 500));
  try { rmSync(work, { recursive: true, force: true }); } catch {}
}
