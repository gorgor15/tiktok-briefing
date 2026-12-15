"""브리핑 데이터 → 아이폰 위젯용 briefing.json (+ thumbs/{videoId}.jpg)
사용: python3 widget_json.py <브리핑.json> <썸네일폴더> <출력경로>
브리핑.json = {at, note, items:[{cat,name,views,hours,user,url,coupang?}], total?}
상위 8개의 썸네일을 출력 폴더의 thumbs/ 에 120px 폭 JPEG로 복사하고, 위젯이 받을 주소(img)를 넣는다.
thumb(base64)는 예전 Scriptable 위젯용으로 남겨 둔다.
"""
import json, sys, base64, io, os
from PIL import Image

RAW = "https://raw.githubusercontent.com/gorgor15/tiktok-briefing/data/thumbs/"
src, tdir, out = sys.argv[1:4]
b = json.load(open(src))
items = sorted(b["items"], key=lambda i: -int(i["views"]))
odir = os.path.join(os.path.dirname(os.path.abspath(out)), "thumbs")
os.makedirs(odir, exist_ok=True)
keep = set()
top = []
for i in items[:8]:
    vid = i["url"].rstrip("/").rsplit("/", 1)[-1]
    p = os.path.join(tdir, vid + ".jpg")
    th, img = "", ""
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
        im = im.resize((120, round(im.height * 120 / im.width)))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=72)
        open(os.path.join(odir, vid + ".jpg"), "wb").write(buf.getvalue())
        th, img = base64.b64encode(buf.getvalue()).decode(), RAW + vid + ".jpg"
        keep.add(vid + ".jpg")
    row = {k: i.get(k) for k in ("cat", "name", "views", "hours", "user", "url")}
    row.update({"coupang": bool(i.get("coupang")), "img": img, "thumb": th})
    top.append(row)
for f in os.listdir(odir):   # 상위 8개가 아닌 옛 썸네일은 지운다
    if f.endswith(".jpg") and f not in keep:
        os.remove(os.path.join(odir, f))
cats = {}
for i in items:
    cats[i.get("cat") or "기타"] = cats.get(i.get("cat") or "기타", 0) + 1
json.dump({"at": b["at"], "note": b.get("note", ""), "total": b.get("total", len(items)),
           "coupang": sum(1 for i in items if i.get("coupang")), "cats": cats, "top": top,
           "page": "https://claude.ai/artifact/Tys8y27nFqRJyHVpCoenXB"},
          open(out, "w"), ensure_ascii=False)
print(out, os.path.getsize(out), "bytes,", len(keep), "thumbs")
