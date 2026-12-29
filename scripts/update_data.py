#!/usr/bin/env python3
"""
My Economy v1.9.3 — Skrip Auto-Update Data Repo GitHub (100% Python Standard Library)

Memperbarui 4 file JSON statis di folder data/:
  1. data/rates.json       <- Kurs spot USD/IDR & 5 valas silang (open.er-api.com -> fallback frankfurter.app)
  2. data/fx-history.json  <- Riwayat harian USD/IDR (hingga 30 titik terakhir)
  3. data/macro.json       <- Data The Fed / AS (opsional via env FRED_API_KEY di GitHub Secrets; jika kosong dipertahankan)
  4. data/news.json        <- Agregasi RSS/Atom berita ekonomi & bank sentral (perlu verifikasi URL feed saat uji coba pertama)

Prinsip keamanan:
  - Jika salah satu sumber gagal / timeout / kosong, file JSON lama TIDAK ditimpa.
  - Tidak ada API key yang ditanam di kode frontend maupun di repositori.
  - Gunakan --dry-run untuk menguji output tanpa menulis file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import email.utils
import html as html_mod
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
USER_AGENT = "MyEconomy-GitHubActions/1.9.3 (+https://pages.github.com/)"
CROSS_CODES = ("EUR", "SGD", "JPY", "CNY", "GBP")
MAX_HISTORY_POINTS = 30
MAX_NEWS_ITEMS = 20

# Endpoint kurs publik yang sama dengan fetchLiveFx() di index.html
FX_PRIMARY_URL = "https://open.er-api.com/v6/latest/USD"
FX_FALLBACK_URL = "https://api.frankfurter.app/latest?from=USD&to=IDR,EUR,SGD,JPY,CNY,GBP"

# Daftar RSS/Atom berita ekonomi & bank sentral (dapat ditambah/ubah kapan saja).
# PENTING: Verifikasi kembali URL RSS saat pertama kali menjalankan tab Actions -> Run workflow.
NEWS_FEEDS: List[Dict[str, str]] = [
    {
        "name": "Federal Reserve — Monetary Press Releases",
        "url": "https://www.federalreserve.gov/feeds/press_monetary.xml",
        "default_tag": "The Fed",
    },
    {
        "name": "Federal Reserve — All Press Releases",
        "url": "https://www.federalreserve.gov/feeds/press_all.xml",
        "default_tag": "The Fed",
    },
    # Contoh slot tambahan (aktifkan setelah URL RSS resminya diverifikasi):
    # {"name": "ECB Press Releases", "url": "https://www.ecb.europa.eu/rss/press.html", "default_tag": "Global"},
    # {"name": "Bank Indonesia Siaran Pers", "url": "<ISI_URL_RSS_TERVERIFIKASI>", "default_tag": "RI"},
]

# Seri opsional FRED API (aktif HANYA jika secret FRED_API_KEY diset di GitHub Settings -> Secrets).
# Verifikasi series_id & satuan di situs FRED saat pertama kali mengaktifkan FRED_API_KEY.
FRED_SERIES = {
    "fed_lower": "DFEDTARL",   # Federal Funds Target Range - Lower Limit (%)
    "fed_upper": "DFEDTARU",   # Federal Funds Target Range - Upper Limit (%)
    "cpi_index": "CPIAUCSL",   # US CPI Index (untuk hitung YoY jika >= 13 observasi bulanan)
}


def now_utc_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def today_wib_date() -> str:
    wib = dt.timezone(dt.timedelta(hours=7))
    return dt.datetime.now(wib).strftime("%Y-%m-%d")


def load_json(path: Path, default: Any) -> Any:
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def write_json_atomic(path: Path, payload: Any, dry_run: bool = False) -> None:
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if dry_run:
        print(f"[DRY-RUN] Akan menulis {path.relative_to(ROOT)} ({len(text.encode('utf-8'))} byte)")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        f.write(text)
    tmp.replace(path)
    print(f"[OK] Tersimpan: {path.relative_to(ROOT)}")


def http_get_bytes(url: str, timeout: int = 12) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def http_get_json(url: str, timeout: int = 12) -> Dict[str, Any]:
    raw = http_get_bytes(url, timeout=timeout)
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Respons JSON bukan objek.")
    return data


def strip_html(text: str) -> str:
    unesc = html_mod.unescape(text or "")
    cleaned = re.sub(r"<[^>]+>", " ", unesc)
    return re.sub(r"\s+", " ", cleaned).strip()


def infer_tags(title: str, summary: str, default_tag: str = "") -> List[str]:
    hay = f"{title} {summary}".lower()
    tags: List[str] = []
    if default_tag:
        tags.append(default_tag)
    rules = [
        ("The Fed", ("fomc", "federal reserve", "the fed", "powell", "fed funds")),
        ("Kurs", ("rupiah", "usd/idr", "exchange rate", "dollar", "currency", "fx", "valas", "dxy")),
        ("Inflasi", ("inflation", "inflasi", "cpi", "ihk", "pce", "price index")),
        ("RI", ("indonesia", "bank indonesia", "bi-rate", "apbn", "bps")),
        ("Global", ("global", "china", "europe", "ecb", "boj", "oil", "tariff", "tarif", "world")),
    ]
    for label, kws in rules:
        if any(k in hay for k in kws) and label not in tags:
            tags.append(label)
    return tags[:4] or ["Global"]


def parse_pub_date(raw: str) -> str:
    if not raw:
        return now_utc_iso()
    try:
        parsed = email.utils.parsedate_to_datetime(raw)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    except Exception:
        pass
    try:
        iso_norm = raw.strip().replace("Z", "+00:00")
        parsed = dt.datetime.fromisoformat(iso_norm)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    except Exception:
        return now_utc_iso()


def parse_rss_or_atom(xml_bytes: bytes, source_name: str, default_tag: str) -> List[Dict[str, Any]]:
    root = ET.fromstring(xml_bytes)
    items: List[Dict[str, Any]] = []

    def local_name(tag: str) -> str:
        return tag.rsplit("}", 1)[-1].lower()

    for elem in root.iter():
        lname = local_name(elem.tag)
        if lname not in ("item", "entry"):
            continue
        title = link = desc = pub = ""
        for ch in elem:
            cname = local_name(ch.tag)
            txt = (ch.text or "").strip()
            if cname == "title" and not title:
                title = strip_html(txt)
            elif cname == "link" and not link:
                href = ch.attrib.get("href", "").strip()
                link = href or txt
            elif cname in ("description", "summary", "content") and not desc:
                desc = strip_html(txt)
            elif cname in ("pubdate", "published", "updated", "date") and not pub:
                pub = txt
        if not title:
            continue
        safe_link = link if link.startswith(("https://", "http://")) else ""
        if len(desc) > 220:
            desc = desc[:217].rstrip() + "..."
        items.append({
            "title": title,
            "source": source_name,
            "url": safe_link,
            "publishedAt": parse_pub_date(pub),
            "summary": desc,
            "tags": infer_tags(title, desc, default_tag),
        })
    return items


# ---------- 1. UPDATE KURS (rates.json & fx-history.json) ----------
def update_rates(dry_run: bool = False) -> bool:
    rates_path = DATA_DIR / "rates.json"
    hist_path = DATA_DIR / "fx-history.json"
    prev_rates = load_json(rates_path, {})
    prev_hist = load_json(hist_path, {"points": []})

    fetched = None
    source_used = ""
    for src_name, url in (("open.er-api.com", FX_PRIMARY_URL), ("api.frankfurter.app", FX_FALLBACK_URL)):
        try:
            payload = http_get_json(url)
            r = payload.get("rates")
            if isinstance(r, dict) and float(r.get("IDR", 0)) > 1000:
                fetched = r
                source_used = src_name
                break
        except Exception as exc:
            print(f"[WARN] Kurs via {src_name} gagal: {exc}")

    if not fetched:
        print("[SKIP] Semua sumber kurs gagal — mempertahankan data/rates.json & data/fx-history.json lama.")
        return False

    idr_per_usd = float(fetched["IDR"])
    usd_idr = round(idr_per_usd)
    cross: Dict[str, float] = {}
    for code in CROSS_CODES:
        val = fetched.get(code)
        if val is None:
            continue
        try:
            denom = float(val)
            if denom > 0:
                cross[code] = round(idr_per_usd / denom, 2) if code == "JPY" else round(idr_per_usd / denom)
        except Exception:
            pass

    today = today_wib_date()
    points: List[Dict[str, Any]] = []
    for p in prev_hist.get("points", []):
        if isinstance(p, dict) and p.get("date") and p.get("usdIdr"):
            points.append({"date": str(p["date"]), "usdIdr": round(float(p["usdIdr"])), "source": str(p.get("source", "snapshot"))})

    # Perbarui atau tambahkan titik hari ini (1 entri per tanggal WIB)
    points = [p for p in points if p["date"] != today]
    points.append({"date": today, "usdIdr": usd_idr, "source": "live"})
    points.sort(key=lambda x: x["date"])
    points = points[-MAX_HISTORY_POINTS:]

    prev_usd_idr: Optional[int] = None
    change_pct: Optional[float] = None
    if len(points) >= 2:
        prev_usd_idr = int(points[-2]["usdIdr"])
        if prev_usd_idr > 0:
            change_pct = round(((usd_idr - prev_usd_idr) / prev_usd_idr) * 100, 3)
    elif isinstance(prev_rates.get("usdIdr"), (int, float)) and int(prev_rates["usdIdr"]) != usd_idr:
        prev_usd_idr = int(prev_rates["usdIdr"])
        change_pct = round(((usd_idr - prev_usd_idr) / prev_usd_idr) * 100, 3)

    stamp = now_utc_iso()
    rates_out = {
        "status": "live",
        "source": source_used,
        "date": today,
        "updatedAt": stamp,
        "usdIdr": usd_idr,
        "prevUsdIdr": prev_usd_idr,
        "changePct": change_pct,
        "cross": cross,
        "note": f"Diperbarui otomatis oleh GitHub Actions via {source_used}.",
    }
    hist_out = {
        "status": "live",
        "updatedAt": stamp,
        "maxPoints": MAX_HISTORY_POINTS,
        "points": points,
        "note": "Riwayat kurs harian USD/IDR (WIB) untuk grafik tren di tab Global.",
    }
    write_json_atomic(rates_path, rates_out, dry_run=dry_run)
    write_json_atomic(hist_path, hist_out, dry_run=dry_run)
    return True


# ---------- 2. UPDATE MAKRO & THE FED (macro.json via FRED_API_KEY opsional) ----------
def fetch_fred_observations(series_id: str, api_key: str, limit: int = 14) -> List[Dict[str, Any]]:
    qs = urllib.parse.urlencode({
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "sort_order": "desc",
        "limit": str(limit),
    })
    url = f"https://api.stlouisfed.org/fred/series/observations?{qs}"
    data = http_get_json(url, timeout=15)
    obs = data.get("observations", [])
    return [o for o in obs if isinstance(o, dict) and o.get("value") not in (None, "", ".")]


def fmt_pct_id(val: float, dec: int = 2) -> str:
    return f"{val:.{dec}f}".replace(".", ",") + "%"


def update_macro(dry_run: bool = False) -> bool:
    macro_path = DATA_DIR / "macro.json"
    current = load_json(macro_path, {})
    api_key = os.getenv("FRED_API_KEY", "").strip()
    if not api_key:
        print("[SKIP] FRED_API_KEY belum diset di GitHub Secrets — mempertahankan data/macro.json lama.")
        return False

    updated = dict(current)
    sources = dict(current.get("sources", {})) if isinstance(current.get("sources"), dict) else {}
    any_change = False

    try:
        low_obs = fetch_fred_observations(FRED_SERIES["fed_lower"], api_key, limit=3)
        high_obs = fetch_fred_observations(FRED_SERIES["fed_upper"], api_key, limit=3)
        if low_obs and high_obs:
            lo = float(low_obs[0]["value"])
            hi = float(high_obs[0]["value"])
            updated["fed"] = f"{fmt_pct_id(lo)} – {fmt_pct_id(hi)}"
            sources["fed"] = f"FRED ({FRED_SERIES['fed_lower']}/{FRED_SERIES['fed_upper']}) per {high_obs[0].get('date', '')}"
            any_change = True
    except Exception as exc:
        print(f"[WARN] FRED Fed Funds gagal: {exc}")

    try:
        cpi_obs = fetch_fred_observations(FRED_SERIES["cpi_index"], api_key, limit=14)
        if len(cpi_obs) >= 13:
            latest = float(cpi_obs[0]["value"])
            year_ago = float(cpi_obs[12]["value"])
            if year_ago > 0:
                yoy = round(((latest - year_ago) / year_ago) * 100, 2)
                updated["infAS"] = yoy
                sources["infAS"] = f"FRED ({FRED_SERIES['cpi_index']} YoY) per {cpi_obs[0].get('date', '')}"
                any_change = True
    except Exception as exc:
        print(f"[WARN] FRED CPI AS gagal: {exc}")

    if not any_change:
        print("[SKIP] Tidak ada data FRED baru yang berhasil dibaca — mempertahankan data/macro.json lama.")
        return False

    updated["status"] = "live"
    updated["updatedAt"] = now_utc_iso()
    updated["sources"] = sources
    updated["note"] = "Indikator AS diperbarui via FRED API; indikator RI tetap dapat diedit manual di data/macro.json."
    write_json_atomic(macro_path, updated, dry_run=dry_run)
    return True


# ---------- 3. UPDATE BERITA EKONOMI & BANK SENTRAL (news.json via RSS/Atom) ----------
def update_news(dry_run: bool = False) -> bool:
    news_path = DATA_DIR / "news.json"
    collected: List[Dict[str, Any]] = []
    ok_feeds: List[str] = []

    for feed in NEWS_FEEDS:
        name = feed.get("name", "RSS Feed")
        url = feed.get("url", "").strip()
        if not url.startswith(("https://", "http://")):
            continue
        try:
            raw = http_get_bytes(url, timeout=15)
            parsed = parse_rss_or_atom(raw, name, feed.get("default_tag", "Global"))
            if parsed:
                collected.extend(parsed)
                ok_feeds.append(name)
                print(f"[INFO] Feed OK: {name} ({len(parsed)} item)")
        except Exception as exc:
            print(f"[WARN] Feed gagal ({name}): {exc}")

    if not collected:
        print("[SKIP] Tidak ada item berita baru dari RSS — mempertahankan data/news.json lama.")
        return False

    # Deduplikasi berdasarkan URL (fallback: judul lowercase)
    seen = set()
    dedup: List[Dict[str, Any]] = []
    collected.sort(key=lambda x: x.get("publishedAt", ""), reverse=True)
    for it in collected:
        key = (it.get("url") or it.get("title", "")).strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        dedup.append(it)
        if len(dedup) >= MAX_NEWS_ITEMS:
            break

    out = {
        "status": "live",
        "updatedAt": now_utc_iso(),
        "sources": ok_feeds,
        "items": dedup,
        "note": "Diperbarui otomatis dari feed RSS/Atom resmi. Terpisah dari 8 headline latihan Lab Dekoder Berita.",
    }
    write_json_atomic(news_path, out, dry_run=dry_run)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Update data/*.json My Economy")
    parser.add_argument("--only", choices=("all", "rates", "macro", "news"), default="all")
    parser.add_argument("--dry-run", action="store_true", help="Uji tanpa menulis file JSON")
    args = parser.parse_args()

    print(f"=== My Economy Data Updater ({now_utc_iso()}) | mode={args.only} dry_run={args.dry_run} ===")
    if args.only in ("all", "rates"):
        update_rates(dry_run=args.dry_run)
    if args.only in ("all", "macro"):
        update_macro(dry_run=args.dry_run)
    if args.only in ("all", "news"):
        update_news(dry_run=args.dry_run)
    print("=== Selesai ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
