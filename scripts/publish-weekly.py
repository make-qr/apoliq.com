# -*- coding: utf-8 -*-
"""Đưa bài kiểm nghiệm đã đến hạn từ hàng đợi ra trang tin."""
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = Path(__file__).resolve().parent / "weekly-queue"
TODAY = date.today().isoformat()


def prepend(text, needle, insert, marker):
    if marker in text:
        return text
    if needle not in text:
        raise SystemExit("missing needle " + needle[:60])
    return text.replace(needle, needle + insert, 1)


def main():
    manifest = json.loads((QUEUE / "manifest.json").read_text(encoding="utf-8"))
    posted = 0
    for item in manifest:
        if item["date"] > TODAY:
            continue
        src = QUEUE / f"{item['slug']}.html"
        dest = ROOT / "tin-tuc" / f"{item['slug']}.html"
        if dest.exists():
            continue
        dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        card = (
            '\n        <li class="news-item-card">\n'
            f'          <a class="news-item-link" href="{item["slug"]}.html">\n'
            f'            <img class="news-thumb-img" src="../images/tin-tuc/{item["slug"]}-hero.jpg?v=1" alt="{item["title"]}" width="160" height="100" loading="lazy">\n'
            f'            <span class="news-item-title">{item["title"]}</span>\n'
            "          </a>\n        </li>"
        )
        index = ROOT / "tin-tuc" / "index.html"
        index.write_text(prepend(index.read_text(encoding="utf-8"), '<ul class="news-list news-list-dense news-list-photos">', card, item["slug"] + ".html"), encoding="utf-8")
        home_li = (
            f'<li><img class="news-thumb-img" src="images/tin-tuc/{item["slug"]}-hero.jpg?v=1" alt="" width="72" height="72" loading="lazy">'
            f'<div><a href="tin-tuc/{item["slug"]}.html">{item["title"]}</a></div></li>'
        )
        home = ROOT / "index.html"
        home.write_text(prepend(home.read_text(encoding="utf-8"), '<div class="panel-body"><ul class="news-list">', home_li, "tin-tuc/" + item["slug"]), encoding="utf-8")
        posts_path = ROOT / "tin-tuc" / "posts.json"
        posts = json.loads(posts_path.read_text(encoding="utf-8"))
        posts = [p for p in posts if p.get("slug") != item["slug"]]
        y, m, d = item["date"].split("-")
        posts.insert(0, {
            "slug": item["slug"], "title": item["title"], "description": item["description"],
            "lead": item["lead"], "tag": item["tag"], "date": f"{d}/{m}/{y}",
            "hero": f"../images/tin-tuc/{item['slug']}-hero.jpg",
            "inline": f"../images/tin-tuc/{item['slug']}-inline.jpg",
        })
        posts_path.write_text(json.dumps(posts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        posted += 1
        print("posted", item["slug"])
    print("posted_count", posted, "today", TODAY)


if __name__ == "__main__":
    main()
