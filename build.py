"""Đọc RSS các báo -> tạo báo lật và tin nhắn Zalo. Không cần cài thêm thư viện."""
import gzip, html, re, shutil, sys, time, urllib.error, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

# ====== PHẦN BẠN CÓ THỂ CHỈNH ======
SITE = "https://levyhodac.github.io/diem-tin-24h-cb11td/"
TEN_BAO = "Điểm tin 24h"
NHOM = "Dành cho cô chú anh chị CB11TĐ"
# Địa chỉ không có đuôi .rss sẽ được đọc như trang danh sách bài.
# Mỗi báo: (mã trên link, tên báo, trang chủ, [(tên mục, địa chỉ RSS, số tin)]). Mỗi trang 2 tin nên để số chẵn.
BAO = [
    ("dang-cong-san", "Cổng thông tin điện tử Đảng Cộng sản Việt Nam", "dangcongsan.vn", [
        ("Tin tức", "https://dangcongsan.vn/tin-hoat-dong", 8),
        ("Xây dựng Đảng", "https://dangcongsan.vn/xay-dung-dang", 4)]),
    ("thanh-nien", "Báo Thanh Niên", "thanhnien.vn", [
        ("Chính trị", "https://thanhnien.vn/rss/chinh-tri.rss", 4),
        ("Thời sự", "https://thanhnien.vn/rss/thoi-su.rss", 4),
        ("Thế giới", "https://thanhnien.vn/rss/the-gioi.rss", 2),
        ("Tin mới", "https://thanhnien.vn/rss/home.rss", 6)]),
    ("tuoi-tre", "Báo Tuổi Trẻ", "tuoitre.vn", [
        ("Thời sự", "https://tuoitre.vn/rss/thoi-su.rss", 6),
        ("Thế giới", "https://tuoitre.vn/the-gioi.rss", 4),
        ("Tin mới", "https://tuoitre.vn/home.rss", 6)]),
    ("nhan-dan", "Báo Nhân Dân", "nhandan.vn", [
        ("Chính trị", "https://nhandan.vn/rss/chinhtri-1171.rss", 4),
        ("Xã hội", "https://nhandan.vn/rss/xahoi-1211.rss", 4),
        ("Thế giới", "https://nhandan.vn/rss/thegioi-1231.rss", 2),
        ("Tin mới", "https://nhandan.vn/rss/home.rss", 6)]),
]
# Nút mở trang ngoài: (tên, ghi chú, link)
LIEN_KET = []
SO_TIN_ZALO = 6
SO_NGAY = 7  # trang không có RSS: chỉ lấy tin trong số ngày này
DAI_TOI_DA = 230  # số ký tự tối đa của đoạn dẫn
# ===================================

VN = timezone(timedelta(hours=7))
NOW = datetime.now(VN)
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
esc = html.escape
NHAT_KY = []  # ghi ra docs/trang-thai.txt để dễ tìm lỗi


def ghi(chu):
    print(chu)
    NHAT_KY.append(chu)


def clean(s):
    s = re.sub(r"<[^>]+>", " ", html.unescape(s or ""))
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def shorten(s):
    return s if len(s) <= DAI_TOI_DA else s[:DAI_TOI_DA].rsplit(" ", 1)[0].rstrip(",.;: ") + "…"


def when(s):
    s = re.sub(r"([+-]\d\d):(\d\d)$", r"\1\2", (s or "").strip())  # Nhân Dân ghi +07:00
    try:
        d = parsedate_to_datetime(s)
    except (TypeError, ValueError, IndexError):
        try:
            d = datetime.strptime(s, "%m/%d/%Y %I:%M:%S %p")  # Tuổi Trẻ ghi kiểu Mỹ
        except ValueError:
            return None
    return d.astimezone(VN) if d.tzinfo else d.replace(tzinfo=VN)


def giai_nen(data):
    """Một số báo luôn gửi dữ liệu nén."""
    for _ in range(2):
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
    return data


def tai(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; DiemTin24h/1.0)", "Accept-Encoding": "gzip"})
    for lan in (1, 2):  # mạng chập chờn thì thử lại một lần
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return giai_nen(r.read())
        except urllib.error.HTTPError:
            raise  # báo từ chối thì thôi, không thử lại
        except OSError:
            if lan == 2:
                raise
            time.sleep(5)


def doc_xml(data):
    try:
        return ET.fromstring(data.strip())
    except ET.ParseError as e:
        ghi(f"RSS có lỗi định dạng ({e}; mở đầu: {data[:12]!r}), đọc lại sau khi làm sạch")
        t = data.decode("utf-8", "replace")
        t = re.sub(r"[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]", "", t)
        t = re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)", "&amp;", t[max(0, t.find("<")):])
        return ET.fromstring(re.sub(r"^<\?xml.*?\?>", "", t, flags=re.S).strip())


class DocTrang(HTMLParser):
    """Gom chữ theo thứ tự trên trang, kèm link chứa nó (nếu có)."""
    def __init__(self):
        super().__init__()
        self.ra, self.link, self.bo = [], None, 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.bo += 1
        elif tag == "a":
            self.link = dict(attrs).get("href") or ""
            self.ra.append([self.link, ""])
        elif tag not in ("b", "i", "em", "strong", "span"):
            self.ra.append([self.link, ""])

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.bo = max(0, self.bo - 1)
        elif tag not in ("b", "i", "em", "strong", "span"):
            if tag == "a":
                self.link = None
            self.ra.append([self.link, ""])

    def handle_data(self, data):
        if not self.bo and self.ra:
            self.ra[-1][1] += data


def read_page(url):
    """Đọc trang danh sách bài (báo không có RSS)."""
    try:
        d = DocTrang()
        d.feed(tai(url).decode("utf-8", "replace"))
    except Exception as e:
        ghi(f"CẢNH BÁO: không đọc được {url}: {e}")
        return []
    mau, bai, x = url.rstrip("/") + "/", {}, None
    for link, chu in d.ra:
        chu = clean(chu)
        if link is not None:
            u = urljoin(url, link).split("?")[0].split("#")[0]
            if not (u.startswith(mau) and u.endswith(".html")):
                if chu:
                    x = None
                continue
            x = bai.setdefault(u, dict(title="", link=u, desc="", t=None, ngay=True))
            if not x["title"] and len(chu) >= 15:
                x["title"] = chu
                continue
        if x and x["title"] and chu:
            m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", chu)
            if m and len(chu) < 40:
                if not x["t"]:
                    try:
                        x["t"] = datetime(int(m[3]), int(m[2]), int(m[1]), tzinfo=VN)
                    except ValueError:
                        pass
            elif not x["desc"] and len(chu) >= 40 and chu != x["title"]:
                x["desc"] = shorten(chu)
    tat = [b for b in bai.values() if b["title"]]
    # Bài không rõ ngày thì bỏ, vì có thể là bài cũ trong mục "Tin đọc nhiều"
    items = sorted((b for b in tat if b["t"] and b["t"] > NOW - timedelta(days=SO_NGAY)), key=lambda b: b["t"], reverse=True)
    ghi(f"{url}: {len(items)} tin mới (trang có {len(tat)} bài, {sum(bool(b['t']) for b in tat)} bài rõ ngày)")
    return items


def read_feed(url):
    if not url.endswith(".rss"):
        return read_page(url)
    try:
        root = doc_xml(tai(url))
    except Exception as e:
        ghi(f"CẢNH BÁO: không đọc được {url}: {e}")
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
    ghi(f"{url}: {len(items)} tin mới")
    return items


def collect(muc):
    seen, sections, thua = set(), [], []

    def lay(ds, n):
        ra = []
        for x in ds:
            key = x["title"].lower()
            if len(ra) < n and key not in seen and x["link"] not in seen:
                seen.update((key, x["link"]))
                ra.append(x)
        return ra

    for name, url, n in muc:
        ds = read_feed(url)
        sections.append((name, lay(ds, n)))
        thua.append(ds)
    # Mục nào thiếu tin thì lấy bù từ mục còn dư (ưu tiên mục cuối)
    thieu = sum(n for _, _, n in muc) - sum(len(p) for _, p in sections)
    for (_, p), ds in list(zip(sections, thua))[::-1]:
        them = lay(ds, thieu)
        p += them
        thieu -= len(them)
    return [(name, p) for name, p in sections if p]


def highlights(sections):
    """Lấy xen kẽ mỗi mục một tin."""
    return [p[i] for i in range(max(len(p) for _, p in sections)) for _, p in sections if i < len(p)]


def ngan(ten):
    return ten.removeprefix("Báo ").replace("thông tin điện tử ", "")


def giong(a, b):
    """Hai tiêu đề có vẻ cùng một sự kiện (trùng nhiều từ)."""
    a, b = (set(re.findall(r"\w+", x.lower())) for x in (a, b))
    return len(a & b) > 0.5 * min(len(a), len(b))


def tin_zalo(papers):
    """Lấy xen kẽ từng báo, bỏ tin trùng sự kiện."""
    out, tops = [], [(ten, highlights(sec)) for _, ten, sec in papers]
    for i in range(max(len(t) for _, t in tops)):
        for ten, t in tops:
            if i < len(t) and len(out) < SO_TIN_ZALO and not any(giong(t[i]["title"], x) for x, _ in out):
                out.append((t[i]["title"], ngan(ten)))
    return out


def story(x):
    t = x["t"].strftime("%d/%m" if x.get("ngay") else "%H:%M %d/%m") if x["t"] else ""
    return (f'<article><h2>{esc(x["title"])}</h2><p>{esc(x["desc"])}</p>'
            f'<a href="{esc(x["link"])}" target="_blank" rel="noopener">Đọc bài gốc ›</a><small>{t}</small></article>')


def ngay_vn(d):
    return f"{d[8:]}/{d[5:7]}/{d[:4]}"


def cuon_bao(ma, ten, web, sections, day, date_vn, days):
    """Tạo một cuốn báo lật."""
    top = highlights(sections)
    pages = [f'<div class="page cover"><div class="in"><header><h1>{esc(TEN_BAO)}</h1><b class="ten">{esc(ten)}</b><b>{date_vn}</b><i>{esc(NHOM)}</i></header>'
             f'<button class="be-co" type="button" data-tin="{sum(len(p) for _, p in sections)}"><span class="loi">Kính chào cô chú anh chị!</span></button>'
             '<h3>Tin nổi bật</h3><ol>' + "".join(f'<li>{esc(x["title"])}</li>' for x in top[:3]) + "</ol></div></div>"]
    for name, items in sections:
        for i in range(0, len(items), 2):
            pages.append(f'<div class="page"><div class="in"><h3>{esc(name)}</h3>' + "".join(map(story, items[i:i + 2]))
                         + f"</div><footer>{len(pages) + 1}</footer></div>")
    olds = "".join(f'<li><a href="{SITE}{d}/{ma}/">Số ngày {ngay_vn(d)}</a></li>'
                   for d in days if (OUT / d / ma / "index.html").exists())
    pages.append('<div class="page cover cuoi-bao"><div class="in"><button class="be-co" type="button"><span class="loi">'
                 'Cảm ơn cô chú anh chị đã đọc! Mời bấm "Chọn báo" để xem báo khác ạ.</span></button><h3>Các số trước</h3><ul>' + (olds or "<li>Đây là số đầu tiên.</li>")
                 + f'</ul><p class="note">Tin và đoạn dẫn lấy từ {esc(ten)} ({web}), bản quyền thuộc về nguồn tin. '
                 f"Đây là bản điểm tin nội bộ, phi thương mại, không phải ấn phẩm của {esc(ten)}.</p></div></div>")
    page = ((ROOT / "mau.html").read_text("utf-8").replace("{{TITLE}}", esc(f"{TEN_BAO} ({ten}) - {date_vn}"))
            .replace("{{DESC}}", esc(top[0]["title"])).replace("{{SITE}}", SITE).replace("{{PAGES}}", "\n".join(pages)))
    (OUT / day / ma).mkdir(parents=True, exist_ok=True)
    (OUT / day / ma / "index.html").write_text(page, "utf-8")
    ghi(f"XONG {ten}: {sum(len(p) for _, p in sections)} tin, {len(pages)} trang.")


def main():
    day = NOW.strftime("%Y-%m-%d")
    thu = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"][NOW.weekday()]
    date_vn = f"{thu}, {NOW:%d/%m/%Y}"
    OUT.mkdir(exist_ok=True)
    days = sorted((d.name for d in OUT.iterdir() if re.fullmatch(r"\d{4}-\d\d-\d\d", d.name) and d.name != day), reverse=True)[:6]

    papers, nut = [], []
    for ma, ten, web, muc in BAO:
        sections = collect(muc)
        if sum(len(p) for _, p in sections) >= 4:
            cuon_bao(ma, ten, web, sections, day, date_vn, days)
            papers.append((ma, ten, sections))
            nut.append(f'<a class="bao" href="{SITE}{day}/{ma}/"><b>{esc(ten)}</b><span>{esc(highlights(sections)[0]["title"])}</span></a>')
        else:
            ghi(f"CẢNH BÁO: {ten} lấy được quá ít tin, hôm nay bỏ qua.")
            nut.append(f'<a class="bao tat" href="https://{web}/" target="_blank" rel="noopener"><b>{esc(ten)} ↗</b><span>Hôm nay chưa lấy được tin, bấm để mở trang gốc</span></a>')
    if not papers:
        sys.exit("LỖI: không báo nào lấy được tin, giữ nguyên số cũ.")
    nut += [f'<a class="bao" href="{esc(u)}" target="_blank" rel="noopener"><b>{esc(t)}</b><span>{esc(g)}</span></a>' for t, g, u in LIEN_KET]

    cu = "".join(f'<a href="{SITE}{d}/">{ngay_vn(d)}</a>' for d in days)
    ten_bao = ", ".join(ngan(t) for _, t, _ in papers)
    page = (ROOT / "mau-chon.html").read_text("utf-8")
    for k, v in dict(TITLE=esc(f"{TEN_BAO} - {date_vn}"), DESC=esc(ten_bao), TEN=esc(TEN_BAO), SITE=SITE, SOTIN=str(sum(len(p) for _, _, sec in papers for _, p in sec)), DATE=date_vn, NHOM=esc(NHOM),
                     NUT="\n".join(nut), CU=f'<div class="cu"><h2>Các số trước</h2>{cu}</div>' if cu else "").items():
        page = page.replace("{{" + k + "}}", v)
    (OUT / day / "index.html").write_text(page, "utf-8")
    (OUT / "index.html").write_text(page, "utf-8")
    for f in [*ROOT.glob("*.js"), *ROOT.glob("*.webp")]:
        shutil.copy(f, OUT / f.name)

    msg = "\n".join([f"📰 ĐIỂM TIN 24H - {date_vn}", ""] + [f"{i}. {t} ({b})" for i, (t, b) in enumerate(tin_zalo(papers), 1)]
                    + ["", "👉 Mời cô chú anh chị bấm vào đây, chọn báo để đọc:", f"{SITE}{day}/", "", f"Nguồn: {ten_bao}"])
    z = (ROOT / "mau-zalo.html").read_text("utf-8")
    (OUT / "zalo.html").write_text(z.replace("{{DATE}}", date_vn).replace("{{MSG}}", esc(msg)), "utf-8")
    (OUT / "trang-thai.txt").write_text(f"{NOW:%d/%m/%Y %H:%M}\n" + "\n".join(NHAT_KY), "utf-8")
    print("\n" + msg)


if __name__ == "__main__":
    main()
