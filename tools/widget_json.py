"""브리핑 데이터 → 아이폰 위젯용 widget/briefing.json
사용: python3 widget_json.py <브리핑.json> <썸네일폴더> <출력경로>
브리핑.json = {at, note, items:[{cat,name,views,hours,user,url}], total?}
썸네일폴더 안의 {videoId}.jpg 를 120px 폭으로 줄여 base64로 넣는다 (상위 6개)."""
import json, sys, base64, io, os
from PIL import Image
src, tdir, out = sys.argv[1:4]
b = json.load(open(src))
items = sorted(b["items"], key=lambda i: -int(i["views"]))
top = []
for i in items[:6]:
    vid = i["url"].rstrip("/").rsplit("/", 1)[-1]
    p = os.path.join(tdir, vid + ".jpg")
    th = ""
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
        im = im.resize((120, round(im.height * 120 / im.width)))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=70)
        th = base64.b64encode(buf.getvalue()).decode()
    top.append({k: i[k] for k in ("cat", "name", "views", "hours", "user", "url")} | {"thumb": th})
json.dump({"at": b["at"], "note": b.get("note", ""), "total": b.get("total", len(items)), "top": top,
           "page": "https://claude.ai/artifact/XkJo6fizBqhw5wG3zRRoEL"},
          open(out, "w"), ensure_ascii=False)
print(out, os.path.getsize(out), "bytes")
