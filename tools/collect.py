"""틱톡 쇼핑꿀템 브리핑 — 클라우드 수집기 (컴퓨터·브라우저 필요 없음)

tikwm.com 공개 API의 해시태그 영상 목록(challenge/posts)만 사용한다.
봇 차단(Cloudflare)이 걸린 엔드포인트(검색, 계정별 영상 목록)는 쓰지 않고, 우회도 하지 않는다.

사용:
  python3 collect.py candidates OUT.json        # 최근 72시간·조회수 3천+ 후보
  python3 collect.py related IN.json OUT.json   # IN = {videoId: {"tags":[...], "user": "..."}}
"""
import json, re, sys, time, urllib.request, urllib.parse

H = {"User-Agent": "curl/8.5.0"}
API = "https://www.tikwm.com/api"
GENERAL = ["꿀템", "쇼핑꿀템", "차량꿀템", "낚시꿀템", "캠핑꿀템", "주방꿀템", "살림꿀템", "생활꿀템", "살림템", "꿀템추천", "차량용품", "주방용품", "생활용품", "자취템", "인테리어소품",
           "추천템", "다이소꿀템", "청소꿀템", "욕실꿀템", "자취꿀템", "육아꿀템", "여행꿀템"]
DEEP = {"꿀템": 8}  # 기본보다 더 깊게 보는 태그
COUPANG = ["쿠팡꿀템", "쿠팡추천템", "쿠팡템", "쿠팡추천", "쿠팡필수템"]
SHOP = ("프로필", "링크", "구매", "번호", "쿠팡", "제품", "상품", "광고", "추천", "후기", "꿀템")
MAX_H, MIN_PLAY = 72, 3000


def get(url):
    for attempt in range(3):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30))
            time.sleep(1.1)
            return d
        except Exception:
            time.sleep(3)
    return {}


def tag_videos(tag, pages):
    cid = (get(f"{API}/challenge/info?challenge_name=" + urllib.parse.quote(tag)).get("data") or {}).get("id")
    if not cid:
        return []
    out, cur = [], 0
    for _ in range(pages):
        data = get(f"{API}/challenge/posts?challenge_id={cid}&count=30&cursor={cur}").get("data") or {}
        out += data.get("videos") or []
        if not data.get("hasMore"):
            break
        cur = data.get("cursor")
    return out


def slim(v, now, tag):
    a = v.get("author") or {}
    return {
        "id": str(v.get("video_id")), "user": a.get("unique_id"), "views": int(v.get("play_count") or 0),
        "hours": round((now - int(v.get("create_time") or 0)) / 3600), "desc": (v.get("title") or "")[:300],
        "srcs": [tag], "url": f"https://www.tiktok.com/@{a.get('unique_id')}/video/{v.get('video_id')}",
    }


def candidates(out_path):
    now, items = time.time(), {}
    for tags, pages, cp in ((GENERAL, 5, False), (COUPANG, 8, True)):
        for t in tags:
            for v in tag_videos(t, DEEP.get(t, pages)):
                s = slim(v, now, t)
                if s["hours"] > MAX_H or s["views"] < MIN_PLAY:
                    continue
                if s["id"] in items:
                    items[s["id"]]["srcs"] = sorted(set(items[s["id"]]["srcs"] + [t]))
                else:
                    items[s["id"]] = s
                if cp or "#쿠팡" in s["desc"]:
                    items[s["id"]]["coupang"] = True
                # 페이지 "꿀템" 칩: #꿀템 해시태그가 정확히 달린 영상
                if t == "꿀템" or re.search(r"#꿀템(?![0-9A-Za-z_가-힣])", v.get("title") or ""):
                    items[s["id"]]["kkul"] = True
            print("tag", t, "→", len(items), file=sys.stderr)
    res = sorted(items.values(), key=lambda x: -x["views"])
    json.dump(res, open(out_path, "w"), ensure_ascii=False, indent=0)
    print(len(res), "candidates →", out_path)


def related(in_path, out_path):
    req, now, cache, out = json.load(open(in_path)), time.time(), {}, {}
    for vid, spec in req.items():
        pool = {}
        for t in spec.get("tags", [])[:2]:
            if t not in cache:
                cache[t] = tag_videos(t, 3)
            for v in cache[t]:
                s = slim(v, now, t)
                if s["id"] == vid or s["user"] == spec.get("user") or not any(k in s["desc"] for k in SHOP):
                    continue
                pool[s["id"]] = s
        seen, pick = set(), []
        for s in sorted(pool.values(), key=lambda x: -x["views"]):
            if s["user"] in seen:
                continue
            seen.add(s["user"])
            pick.append({k: s[k] for k in ("user", "views", "hours", "url")})
            if len(pick) == 5:
                break
        out[vid] = pick
        print("related", vid, len(pick), file=sys.stderr)
    json.dump(out, open(out_path, "w"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    if sys.argv[1] == "candidates":
        candidates(sys.argv[2])
    elif sys.argv[1] == "related":
        related(sys.argv[2], sys.argv[3])
