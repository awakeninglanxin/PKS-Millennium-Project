// EEQT 页面探针：DOM + 画布像素 + 自检 + 灯箱 + 夜景 + MD 链接
const puppeteer = require("puppeteer-core");
const path = require("path");
const fs = require("fs");

const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const PAGE = "file:///D:/AAA%E6%88%91%E7%9A%84%E6%96%87%E4%BB%B6/PKS_%E5%8D%83%E7%A6%A7%E9%9A%BE%E9%A2%98_GitHub%E7%89%88/06_36%E5%B0%8F%E6%97%B6%E5%88%B6%E5%8E%86%E6%B3%95/eeqt_chaosgame.html";
const OUT = "D:/AAA我的文件/PKS_千禧难题_GitHub版/_build/eeqt/_shots";

let pass = 0, fail = 0;
const bad = [];
function ck(name, cond, info) {
  if (cond) { pass++; console.log("  ok   " + name); }
  else { fail++; bad.push(name + "  [" + info + "]"); console.log("  FAIL " + name + "  [" + info + "]"); }
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await puppeteer.launch({
    executablePath: CHROME, headless: "new",
    args: ["--allow-file-access-from-files", "--hide-scrollbars", "--force-device-scale-factor=1"],
    defaultViewport: { width: 1440, height: 1000 }
  });
  const page = await browser.newPage();
  const errs = [], cerr = [];
  page.on("pageerror", e => errs.push(String(e)));
  page.on("console", m => { if (m.type() === "error") cerr.push(m.text()); });

  await page.goto(PAGE, { waitUntil: "load", timeout: 60000 });
  await new Promise(r => setTimeout(r, 1500));

  // ---------- 1 结构 ----------
  const cards = await page.$$eval("#galBody .shot", a => a.length);
  ck("画廊卡片 27 张", cards === 27, cards);

  // 懒加载是故意的（27 张 × 40KB 不该同时抢带宽）。
  // 但要验证「27 个文件都是可解码的真图」，所以显式 eager + decode，与懒加载属性分开判定。
  const lazyOk = await page.$$eval("#galBody .shot img", a => a.every(i => i.getAttribute("loading") === "lazy"));
  ck("缩略图启用懒加载", lazyOk === true, lazyOk);
  await page.evaluate(async () => {
    const imgs = Array.from(document.querySelectorAll("#galBody .shot img"));
    imgs.forEach(i => { i.loading = "eager"; });
    await Promise.all(imgs.map(i => new Promise(res => {
      if (i.complete && i.naturalWidth > 0) return res();
      i.onload = res; i.onerror = res;
      setTimeout(res, 8000);
    })));
  });
  await new Promise(r => setTimeout(r, 800));

  const imgs = await page.$$eval("#galBody .shot img", a =>
    a.map(i => ({ src: i.getAttribute("src"), w: i.naturalWidth, full: i.dataset.full })));
  const zero = imgs.filter(i => i.w === 0);
  ck("27 张缩略图全部解码（naturalWidth>0）", zero.length === 0,
    zero.length + " 张 0 宽：" + zero.slice(0, 3).map(z => z.src).join(","));

  const fulls = imgs.map(i => i.full);
  const missFull = fulls.filter(f => {
    const abs = path.join("D:/AAA我的文件/PKS_千禧难题_GitHub版/06_36小时制历法", f);
    return !fs.existsSync(abs) || fs.statSync(abs).size < 40000;
  });
  ck("27 张全尺寸图文件存在且 >40KB", missFull.length === 0, missFull.join(","));

  const uniq = new Set(fulls);
  ck("全尺寸路径 27 个互不相同", uniq.size === 27, uniq.size);

  // ---------- 2 自检 ----------
  const chk = await page.evaluate(() => ({
    txt: document.getElementById("chkSum").textContent,
    rows: document.querySelectorAll("#chk tr").length,
    badRows: document.querySelectorAll("#chk tr.bad").length,
    cls: document.getElementById("chkSum").className
  }));
  ck("页内自检行数 ≥ 8", chk.rows >= 8, chk.rows);
  ck("页内自检全部通过", chk.badRows === 0 && !String(chk.cls).includes("bad"), chk.txt);

  // ---------- 3 表格 ----------
  const tb = await page.evaluate(() => ({
    valley: document.querySelectorAll("#valleyTb tr").length,
    valleyZeros: Array.from(document.querySelectorAll("#valleyTb tr")).map(tr => tr.children[6].textContent.trim()),
    dq: document.querySelectorAll("#dqTb tr").length,
    dqBad: Array.from(document.querySelectorAll("#dqTb tr")).filter(tr => {
      const v = Array.from(tr.children).slice(3, 6).map(td => parseFloat(td.textContent));
      return !(v[0] > v[2] && v[2] >= 0);
    }).length,
    law: document.querySelectorAll("#lawTb tr").length,
    eps: document.querySelectorAll("#epsTb tbody tr").length
  }));
  ck("波谷表 5 行", tb.valley === 5, tb.valley);
  ck("波谷表 5 行全为 0", tb.valleyZeros.every(v => v === "0"), tb.valleyZeros.join(","));
  ck("Dq 表 15 行", tb.dq === 15, tb.dq);
  ck("Dq 表全部 D0>D2≥0", tb.dqBad === 0, tb.dqBad);
  ck("规律表 5 行", tb.law === 5, tb.law);
  ck("ε 表 9 行", tb.eps === 9, tb.eps);

  // ---------- 4 曲线图（判非空白：数彩色像素，不靠颜色种类） ----------
  const chart = await page.evaluate(() => {
    const cv = document.getElementById("dimChart");
    const c = cv.getContext("2d");
    const d = c.getImageData(0, 0, cv.width, cv.height).data;
    let nz = 0, R = 0;
    for (let i = 0; i < d.length; i += 4) {
      if (d[i + 3] > 8) { nz++; if (d[i] > 80 && d[i] > d[i + 1] + 25) R++; }
    }
    return { w: cv.width, h: cv.height, nz, R };
  });
  ck("曲线画布已绘制（非透明像素 > 2 万）", chart.nz > 20000, chart.nz);
  ck("曲线含红色曲线像素（cube 用 #a8352e）", chart.R > 300, chart.R);

  // ---------- 5 投影切换 ----------
  await page.click('#projSeg button[data-p="stereo"]');
  await new Promise(r => setTimeout(r, 400));
  const chart2 = await page.evaluate(() => {
    const cv = document.getElementById("dimChart");
    const d = cv.getContext("2d").getImageData(0, 0, cv.width, cv.height).data;
    let nz = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 8) nz++;
    return nz;
  });
  ck("切到球极投影后重绘成功", chart2 > 20000, chart2);

  // ---------- 6 实验室 ----------
  await new Promise(r => setTimeout(r, 2500));
  // 注意：透明像素的 r=g=b=0，若只判 r+g+b 会把「画布根本没画」当成墨色（假绿）。
  // 必须要求 alpha=255 且确实暗。
  const lab = await page.evaluate(() => {
    const cv = document.getElementById("labC");
    const d = cv.getContext("2d").getImageData(0, 0, cv.width, cv.height).data;
    let opaque = 0, paper = 0, ink = 0;
    for (let i = 0; i < d.length; i += 4) {
      if (d[i + 3] < 250) continue;
      opaque++;
      const r = d[i], g = d[i + 1], b = d[i + 2];
      if (r > 238 && g > 233 && b > 222) paper++;
      else if (r + g + b < 520) ink++;
    }
    return {
      opaque, paper, ink,
      roD: document.getElementById("roD").textContent,
      roN: document.getElementById("roN").textContent,
      roRho: document.getElementById("roRho").textContent,
      roT: document.getElementById("roT").textContent
    };
  });
  ck("实验室画布整幅不透明（putImageData 真的跑了）", lab.opaque === 900 * 900, lab.opaque);
  ck("实验室纸色像素占多数", lab.paper > 900 * 900 * 0.25, lab.paper);
  ck("实验室墨色像素 > 8000", lab.ink > 8000, lab.ink);
  ck("实验室耗时已写入（证明 labRun 跑完）", /^[0-9]+ ms$/.test(lab.roT), lab.roT);
  ck("实验室 D_eff 已算出", /^[0-9]\.[0-9]{3}$/.test(lab.roD), lab.roD);
  ck("实验室 N=8（默认立方体）", lab.roN === "8", lab.roN);
  ck("实验室 ρ=(1−ε)/(1+ε)=0.156", lab.roRho === "0.156", lab.roRho);

  // 改 ε
  await page.evaluate(() => {
    const s = document.getElementById("lbEps");
    s.value = "85"; s.dispatchEvent(new Event("input", { bubbles: true }));
  });
  await new Promise(r => setTimeout(r, 1800));
  const lab2 = await page.evaluate(() => ({
    eps: document.getElementById("lbEpsV").textContent,
    rho: document.getElementById("roRho").textContent,
    d: document.getElementById("roD").textContent
  }));
  ck("ε=0.85 时 ρ=0.081", lab2.rho === "0.081", lab2.rho + " / ε=" + lab2.eps);
  ck("ε 标签同步为 0.85", lab2.eps === "0.85", lab2.eps);

  // 切到 C60：验证 select 监听 + 顶点数与 EEQT_META 一致
  await page.evaluate(() => {
    const s = document.getElementById("lbGeom");
    s.value = "c60_full"; s.dispatchEvent(new Event("change", { bubbles: true }));
  });
  await new Promise(r => setTimeout(r, 4000));
  const lab3 = await page.evaluate(() => ({
    n: document.getElementById("roN").textContent,
    t: document.getElementById("roT").textContent,
    d: document.getElementById("roD").textContent
  }));
  ck("切 C60 后实验室 N=60", lab3.n === "60", lab3.n);
  ck("C60 下 D_eff 仍能算出", /^[0-9]\.[0-9]{3}$/.test(lab3.d), lab3.d);

  // ---------- 7 灯箱 ----------
  await page.evaluate(() => document.querySelectorAll("#galBody .shot")[0].click());
  await new Promise(r => setTimeout(r, 700));
  const lb1 = await page.evaluate(() => ({
    on: document.getElementById("lb").classList.contains("on"),
    src: document.getElementById("lbImg").getAttribute("src"),
    meta: document.getElementById("lbMeta").textContent.trim(),
    w: document.getElementById("lbImg").naturalWidth
  }));
  ck("灯箱打开", lb1.on);
  ck("灯箱用全尺寸图", /\.webp$/.test(lb1.src) && !/_t\.webp$/.test(lb1.src), lb1.src);
  ck("灯箱大图已解码", lb1.w > 900, lb1.w);
  ck("灯箱带参数说明", /N=/.test(lb1.meta) && /ε=/.test(lb1.meta), lb1.meta);

  await page.keyboard.press("ArrowRight");
  await new Promise(r => setTimeout(r, 600));
  const lb2 = await page.evaluate(() => document.getElementById("lbImg").getAttribute("src"));
  ck("→ 翻到下一张（图变化）", lb2 !== lb1.src, lb1.src + " -> " + lb2);
  await page.keyboard.press("Escape");
  await new Promise(r => setTimeout(r, 300));
  const lbClosed = await page.evaluate(() => !document.getElementById("lb").classList.contains("on"));
  ck("Esc 关闭灯箱", lbClosed);

  // ---------- 8 按投影排列 ----------
  await page.click('#galMode button[data-mode="proj"]');
  await new Promise(r => setTimeout(r, 600));
  const order = await page.evaluate(() => Array.from(document.querySelectorAll("#galBody .shot")).map(e => e.dataset.p));
  ck("按投影排列：前 9 张全为 lambert", order.slice(0, 9).every(p => p === "lambert"), order.slice(0, 9).join(","));
  ck("按投影排列仍是 27 张", order.length === 27, order.length);
  await page.click('#galMode button[data-mode="geom"]');
  await new Promise(r => setTimeout(r, 400));

  // ---------- 9 MD 链接 ----------
  const md = await page.evaluate(() => {
    const a = document.querySelector('.mdlink a');
    return a ? { href: a.getAttribute("href"), text: a.textContent.trim(), target: a.target } : null;
  });
  ck("页面有 MD 长文入口", md !== null, JSON.stringify(md));
  if (md) {
    const abs = path.join("D:/AAA我的文件/PKS_千禧难题_GitHub版/06_36小时制历法", decodeURI(md.href));
    ck("MD 文件落地存在且 >8KB", fs.existsSync(abs) && fs.statSync(abs).size > 8000,
      abs + " size=" + (fs.existsSync(abs) ? fs.statSync(abs).size : "MISSING"));
    const mdtxt = fs.existsSync(abs) ? fs.readFileSync(abs, "utf8") : "";
    ck("MD 含 §0 能/不能落地清单", mdtxt.includes("不能落地") && mdtxt.includes("能落地"));
    ck("MD 含量子轨迹落地", mdtxt.includes("量子轨迹"));
    ck("MD 含暗态/无退相干子空间", mdtxt.includes("无退相干子空间"));
    ck("MD 明写不接口热超导", mdtxt.includes("无接口"));
    const dollars = (mdtxt.match(/\$\$/g) || []).length;
    ck("MD 中 $$ 偶数配对", dollars % 2 === 0, dollars);
  }

  // ---------- 10 夜景 ----------
  await page.click("#nightBtn");
  await new Promise(r => setTimeout(r, 500));
  const night = await page.evaluate(() => {
    const b = document.body;
    const cs = getComputedStyle(b);
    const img = document.querySelector(".shot img");
    return {
      cls: b.classList.contains("night"),
      bg: cs.backgroundColor,
      color: cs.color,
      filter: getComputedStyle(img).filter
    };
  });
  ck("夜景类已加", night.cls, night.cls);
  ck("夜景底色变暗", /rgb\(1[0-3]|rgb\([0-9],/.test(night.bg) && night.bg !== "rgb(247, 243, 234)", night.bg);
  ck("夜景文字变亮", night.color.includes("228") || night.color.includes("232"), night.color);
  ck("夜景图片走反相滤镜", night.filter.includes("invert"), night.filter);
  await page.screenshot({ path: OUT + "/night_top.png" });
  await page.click("#nightBtn");
  await new Promise(r => setTimeout(r, 400));

  // 默认必须是亮色（页面铁律）
  const dayBg = await page.evaluate(() => getComputedStyle(document.body).backgroundColor);
  ck("默认是亮色（铁律）", dayBg === "rgb(247, 243, 234)", dayBg);

  // ---------- 11 截图 ----------
  await page.evaluate(() => window.scrollTo(0, 0));
  await new Promise(r => setTimeout(r, 600));
  await page.screenshot({ path: OUT + "/p01_top.png" });

  const shotEl = async (sel, file) => {
    const el = await page.$(sel);
    if (!el) { console.log("  (无元素) " + sel); return; }
    await page.evaluate(s => document.querySelector(s).scrollIntoView({ block: "center", behavior: "instant" }), sel);
    await new Promise(r => setTimeout(r, 400));
    await el.screenshot({ path: OUT + "/" + file });
  };
  await shotEl("#galBody .grp:nth-child(3)", "p02_group_cube.png");
  await shotEl(".chartbox", "p03_chart.png");
  await shotEl(".labwrap", "p04_lab.png");
  await shotEl(".mdlink", "p05_mdlink.png");

  // 全页（高图，谨慎）
  const H = await page.evaluate(() => document.body.scrollHeight);
  console.log("  页面总高", H);
  await page.screenshot({ path: OUT + "/p00_full.png", fullPage: true });

  // ---------- 12 报错 ----------
  ck("无 JS 运行时报错", errs.length === 0, errs.slice(0, 2).join(" | "));
  ck("无 console.error", cerr.length === 0, cerr.slice(0, 2).join(" | "));

  console.log("\n=== 结果 " + pass + " 通过 / " + fail + " 失败 ===");
  if (bad.length) console.log("失败项:\n" + bad.join("\n"));

  await browser.close();
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error("PROBE CRASH", e); process.exit(2); });
