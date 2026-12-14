// 틱톡 쇼핑꿀템 브리핑 — Scriptable 위젯 (아이폰)
// 데이터: 공개 저장소 gorgor15/tiktok-briefing 의 data 브랜치 briefing.json (토큰 필요 없음)

const DATA_URL = "https://raw.githubusercontent.com/gorgor15/tiktok-briefing/data/briefing.json";
const RED = new Color("#e8251a");
const BG = new Color("#111417");
const MUTE = new Color("#9aa4ad");

async function load() {
  const fm = FileManager.local();
  const cache = fm.joinPath(fm.cacheDirectory(), "tiktok_briefing.json");
  try {
    const r = new Request(`${DATA_URL}?t=${Date.now()}`);
    const txt = await r.loadString();
    const data = JSON.parse(txt);
    if (!data.top) throw new Error("데이터 형식 오류");
    fm.writeString(cache, txt);
    return data;
  } catch (e) {
    if (fm.fileExists(cache)) { const d = JSON.parse(fm.readString(cache)); d.stale = true; return d; }
    throw e;
  }
}

const fmt = n => n >= 10000 ? (n / 10000).toFixed(n >= 100000 ? 0 : 1).replace(/\.0$/, "") + "만" : Number(n).toLocaleString("ko-KR");
const img = b64 => b64 ? Image.fromData(Data.fromBase64String(b64)) : null;

function text(stack, s, size, color, weight = "regular", lines = 1) {
  const t = stack.addText(String(s));
  t.font = weight === "bold" ? Font.boldSystemFont(size) : weight === "heavy" ? Font.heavySystemFont(size) : Font.systemFont(size);
  t.textColor = color; t.lineLimit = lines;
  return t;
}

function header(w, d) {
  const h = w.addStack(); h.centerAlignContent();
  text(h, "쇼핑꿀템", 13, Color.white(), "heavy");
  h.addSpacer(6);
  text(h, `${d.total}개`, 13, RED, "heavy");
  h.addSpacer();
  text(h, (d.stale ? "⚠︎ " : "") + d.at.slice(5).replace("-", "/"), 11, MUTE);
}

function row(w, it, rank, thumbW) {
  const r = w.addStack(); r.centerAlignContent(); r.url = it.url;
  const im = img(it.thumb);
  if (im && thumbW) {
    const wi = r.addImage(im); wi.imageSize = new Size(thumbW, Math.round(thumbW * 1.5)); wi.cornerRadius = 5;
    r.addSpacer(8);
  }
  text(r, rank, 13, rank <= 3 ? RED : MUTE, "heavy");
  r.addSpacer(6);
  const c = r.addStack(); c.layoutVertically();
  text(c, it.name, 13, Color.white(), "bold");
  text(c, `${fmt(it.views)} · ${it.hours}시간 · ${it.cat}`, 11, MUTE);
}

async function build() {
  const w = new ListWidget();
  w.backgroundColor = BG;
  w.setPadding(12, 14, 12, 14);
  w.refreshAfterDate = new Date(Date.now() + 30 * 60 * 1000);
  let d;
  try { d = await load(); } catch (e) { text(w, "불러오기 실패: " + e.message, 12, Color.white(), "regular", 4); return w; }
  w.url = d.page;
  const fam = config.widgetFamily || "large";
  const top = d.top || [];
  if (fam === "small") {
    header(w, d); w.addSpacer(6);
    const t = top[0];
    if (t) {
      const im = img(t.thumb);
      if (im) { const s = w.addStack(); const wi = s.addImage(im); wi.imageSize = new Size(40, 60); wi.cornerRadius = 5; s.addSpacer(); }
      w.addSpacer(4);
      text(w, t.name, 13, Color.white(), "bold", 2);
      text(w, `${fmt(t.views)} · ${t.hours}시간`, 11, RED, "bold");
    }
  } else if (fam === "medium") {
    header(w, d); w.addSpacer(8);
    const s = w.addStack();
    top.slice(0, 3).forEach((t, i) => {
      const col = s.addStack(); col.layoutVertically(); col.url = t.url;
      const im = img(t.thumb);
      if (im) { const wi = col.addImage(im); wi.imageSize = new Size(52, 78); wi.cornerRadius = 6; }
      col.addSpacer(3);
      text(col, `${i + 1}. ${fmt(t.views)}`, 11, RED, "heavy");
      text(col, t.name, 10, Color.white(), "bold", 2);
      if (i < 2) s.addSpacer();
    });
  } else {
    header(w, d); w.addSpacer(8);
    top.slice(0, 5).forEach((t, i) => { row(w, t, i + 1, 28); if (i < 4) w.addSpacer(6); });
    w.addSpacer();
    if (d.note) text(w, d.note, 10, MUTE);
  }
  return w;
}

const widget = await build();
if (config.runsInWidget) Script.setWidget(widget);
else await widget.presentLarge();
Script.complete();
