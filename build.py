"""Đọc RSS báo Thanh Niên -> tạo báo lật và tin nhắn Zalo. Không cần cài thêm thư viện."""
import html, os, re, shutil, sys, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

# ====== PHẦN BẠN CÓ THỂ CHỈNH ======
SITE = "https://levyhodac.github.io/diem-tin-24h-cb11td/"
TEN_BAO = "Điểm Tin 24h"
NHOM = "Dành cho cô chú anh chị CB11TĐ"
MUC = [  # (tên mục, địa chỉ RSS, số tin). Mỗi trang 2 tin nên để số chẵn.
    ("Chính trị", "https://thanhnien.vn/rss/chinh-tri.rss", 4),
    ("Thời sự", "https://thanhnien.vn/rss/thoi-su.rss", 4),
    ("Thế giới", "https://thanhnien.vn/rss/the-gioi.rss", 2),
    ("Tin 24h", "https://thanhnien.vn/rss/tin-24h.rss", 6),
]
SO_TIN_ZALO = 5
DAI_TOI_DA = 230  # số ký tự tối đa của đoạn dẫn
# ===================================

VN = timezone(timedelta(hours=7))
NOW = datetime.now(VN)
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
esc = html.escape


def clean(s):
    s = re.sub(r"<[^>]+>", " ", html.unescape(s or ""))
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def shorten(s):
    return s if len(s) <= DAI_TOI_DA else s[:DAI_TOI_DA].rsplit(" ", 1)[0].rstrip(",.;: ") + "…"


def when(s):
    try:
        d = parsedate_to_datetime(s)
        return d.astimezone(VN) if d.tzinfo else d.replace(tzinfo=VN)
    except (TypeError, ValueError, IndexError):
        return None


def read_feed(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; DiemTin24h/1.0)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            root = ET.fromstring(r.read().strip())
    except Exception as e:
        print(f"CẢNH BÁO: không đọc được {url}: {e}")
        return []
    items = []
    for it in root.iter("item"):
        title, link = clean(it.findtext("title")), (it.findtext("link") or "").strip()
        if not title or not re.match(r"https?://", link):
            continue
        t = when(it.findtext("pubDate"))
        if t and t < NOW - timedelta(hours=26):
            continue
        items.append(dict(title=title, link=link, desc=shorten(clean(it.findtext("description"))), t=t))
    print(f"{url}: {len(items)} tin mới")
    return items


def collect():
    seen, sections = set(), []
    for name, url, n in MUC:
        picked = []
        for x in read_feed(url):
            key = x["title"].lower()
            if len(picked) < n and key not in seen and x["link"] not in seen:
                seen.update((key, x["link"]))
                picked.append(x)
        if picked:
            sections.append((name, picked))
    return sections


def highlights(sections):
    """Lấy xen kẽ mỗi mục một tin."""
    out = []
    for i in range(max(len(p) for _, p in sections)):
        out += [p[i] for _, p in sections if i < len(p)]
    return out[:SO_TIN_ZALO]


def story(x):
    t = x["t"].strftime("%H:%M %d/%m") if x["t"] else ""
    return (f'<article><h2>{esc(x["title"])}</h2><p>{esc(x["desc"])}</p>'
            f'<a href="{esc(x["link"])}" target="_blank" rel="noopener">Đọc bài gốc ›</a><small>{t}</small></article>')


def main():
    sections = collect()
    total = sum(len(p) for _, p in sections)
    if total < 4:
        sys.exit("LỖI: lấy được quá ít tin, giữ nguyên số báo cũ.")
    top = highlights(sections)
    day = NOW.strftime("%Y-%m-%d")
    thu = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"][NOW.weekday()]
    date_vn = f"{thu}, {NOW:%d/%m/%Y}"

    (OUT / day).mkdir(parents=True, exist_ok=True)
    old = sorted((d.name for d in OUT.iterdir() if re.fullmatch(r"\d{4}-\d\d-\d\d", d.name) and d.name != day), reverse=True)[:6]

    pages = [f'<div class="page cover"><div class="in"><header><h1>{esc(TEN_BAO)}</h1><b>{date_vn}</b><i>{esc(NHOM)}</i></header>'
             '<h3>Tin nổi bật</h3><ol>' + "".join(f'<li>{esc(x["title"])}</li>' for x in top[:4]) + "</ol></div></div>"]
    for name, items in sections:
        for i in range(0, len(items), 2):
            pages.append(f'<div class="page"><div class="in"><h3>{esc(name)}</h3>' + "".join(map(story, items[i:i + 2]))
                         + f"</div><footer>{len(pages) + 1}</footer></div>")
    olds = "".join(f'<li><a href="{SITE}{d}/">Số ngày {d[8:]}/{d[5:7]}/{d[:4]}</a></li>' for d in old)
    pages.append('<div class="page cover"><div class="in"><h3>Các số trước</h3><ul>' + (olds or "<li>Đây là số đầu tiên.</li>")
                 + '</ul><p class="note">Tin và đoạn dẫn lấy từ báo Thanh Niên (thanhnien.vn), bản quyền thuộc về báo. '
                 "Đây là bản điểm tin nội bộ, phi thương mại, không phải ấn phẩm của báo Thanh Niên.</p></div></div>")

    tpl = (ROOT / "mau.html").read_text("utf-8")
    page = (tpl.replace("{{TITLE}}", esc(f"{TEN_BAO} - {date_vn}")).replace("{{DESC}}", esc(top[0]["title"]))
            .replace("{{SITE}}", SITE).replace("{{PAGES}}", "\n".join(pages)))
    (OUT / day / "index.html").write_text(page, "utf-8")
    (OUT / "index.html").write_text(page, "utf-8")
    shutil.copy(ROOT / "page-flip.js", OUT / "page-flip.js")

    msg = "\n".join([f"📰 ĐIỂM TIN 24H - {date_vn}", ""] + [f"{i}. {x['title']}" for i, x in enumerate(top, 1)]
                    + ["", f"👉 Mời cô chú anh chị bấm đọc đầy đủ {total} tin:", f"{SITE}{day}/", "", "Nguồn: báo Thanh Niên"])
    z = (ROOT / "mau-zalo.html").read_text("utf-8")
    (OUT / "zalo.html").write_text(z.replace("{{DATE}}", date_vn).replace("{{MSG}}", esc(msg)), "utf-8")
    print(f"XONG: {total} tin, {len(pages)} trang.\n\n{msg}")


if __name__ == "__main__":
    main()
