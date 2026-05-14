"""
Portfolio Daily Updater
=======================
รันทุกครั้งที่เปิดเครื่อง — ถ้าวันนี้ยังไม่ได้อัพเดทจะดึงราคา + ข่าว
แล้วเพิ่ม section ใหม่ลงใน portfolio.md โดยไม่ลบข้อมูลเดิม

ตั้งค่า: แก้ config.json และ shares.json ก่อนใช้งาน
"""

import sys
import subprocess
import json
import os
from datetime import datetime
from pathlib import Path

# Fix Windows console encoding
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Auto-install yfinance ถ้ายังไม่มี
try:
    import yfinance as yf
except ImportError:
    print("Installing yfinance...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "yfinance", "-q"])
    import yfinance as yf

# ===== โหลด config =====
BASE_DIR = Path(__file__).parent

def load_config() -> dict:
    with open(BASE_DIR / "config.json", encoding="utf-8") as f:
        return json.load(f)

def load_shares() -> dict:
    cfg = load_config()
    with open(BASE_DIR / cfg["shares_file"], encoding="utf-8") as f:
        return json.load(f)

# ===== วันที่ไทย =====
THAI_MONTHS = [
    "ม.ค.","ก.พ.","มี.ค.","เม.ย.","พ.ค.","มิ.ย.",
    "ก.ค.","ส.ค.","ก.ย.","ต.ค.","พ.ย.","ธ.ค."
]

def thai_date(dt: datetime) -> str:
    return f"{dt.day} {THAI_MONTHS[dt.month - 1]} {dt.year + 543}"

# ===== ดึงอัตราแลกเปลี่ยน =====
def get_usd_thb() -> float:
    try:
        rate = yf.Ticker("THB=X").fast_info.last_price
        if rate and rate > 1:
            return round(rate, 2)
        rate2 = yf.Ticker("USDTHB=X").fast_info.last_price
        return round(rate2, 2) if rate2 else 33.0
    except Exception:
        return 33.0

# ===== ดึงราคา + ข่าว =====
def get_data(symbols: list) -> dict:
    result = {}
    for sym in symbols:
        try:
            ticker = yf.Ticker(sym)
            hist   = ticker.history(period="5d")

            if len(hist) >= 2:
                price = float(hist["Close"].iloc[-1])
                prev  = float(hist["Close"].iloc[-2])
            else:
                info  = ticker.fast_info
                price = info.last_price
                prev  = info.previous_close

            chg = price - prev
            pct = (chg / prev * 100) if prev else 0

            news_items = ticker.news or []
            headlines  = []
            for item in news_items[:3]:
                title = (item.get("content", {}).get("title") or
                         item.get("title") or "")
                if title:
                    headlines.append(title)

            result[sym] = {"price": price, "chg": chg, "pct": pct, "headlines": headlines}

        except Exception as e:
            result[sym] = None
            print(f"  WARNING {sym}: {e}")

    return result

# ===== emoji =====
def arrow(pct: float) -> str:
    if pct >= 3:  return "🚀"
    if pct > 0:   return "📈"
    if pct <= -3: return "💥"
    return "📉"

def fmt(val: float, pct=False) -> str:
    return f"{val:+.2f}{'%' if pct else ''}"

# ===== สร้าง section =====
def build_section(data: dict, shares: dict, symbols: list,
                  date_str: str, usd_thb: float) -> str:
    now_str   = datetime.now().strftime("%H:%M")
    total_usd = sum(
        data[s]["price"] * shares.get(s, 0)
        for s in symbols if data.get(s)
    )

    lines = [
        "",
        "---",
        "",
        f"## อัพเดท: {date_str} เวลา {now_str} น.",
        "",
        f"> มูลค่ารวม: **${total_usd:,.2f} USD** (฿{total_usd * usd_thb:,.0f})"
        f"  |  USD/THB ≈ {usd_thb:.2f}  |  Yahoo Finance",
        "",
        "| # | Symbol | หุ้น | ราคา (USD) | มูลค่า (USD) | มูลค่า (THB) | วันนี้ ($) | วันนี้ (%) | |",
        "|--:|:------:|-----:|-----------:|-------------:|-------------:|-----------:|-----------:|:-:|",
    ]

    for i, sym in enumerate(symbols, 1):
        d  = data.get(sym)
        sh = shares.get(sym, 0)
        if d:
            val_usd = d["price"] * sh
            lines.append(
                f"| {i} | {sym} | {sh} | ${d['price']:,.2f} "
                f"| ${val_usd:,.2f} | ฿{val_usd * usd_thb:,.0f} "
                f"| {fmt(d['chg'])} | {fmt(d['pct'], pct=True)} | {arrow(d['pct'])} |"
            )
        else:
            lines.append(f"| {i} | {sym} | {sh} | N/A | — | — | — | — | ❓ |")

    lines += ["", "### สาเหตุการเคลื่อนไหวราคาวันนี้", ""]

    for sym in symbols:
        d = data.get(sym)
        if not d:
            continue
        sign = "+" if d["pct"] >= 0 else ""
        lines.append(f"- **{sym}** ({sign}{d['pct']:.2f}%)")
        if d["headlines"]:
            for h in d["headlines"]:
                lines.append(f"  - {h}")
        else:
            lines.append(f"  - ไม่พบข่าวล่าสุด")

    lines.append("")
    return "\n".join(lines)

# ===== log =====
def log(msg: str, log_file: Path):
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    print(msg)

# ===== main =====
def main():
    cfg      = load_config()
    symbols  = cfg["symbols"]
    pf_file  = BASE_DIR / cfg["portfolio_file"]
    log_file = BASE_DIR / cfg["log_file"]

    now      = datetime.now()
    date_str = thai_date(now)

    with open(pf_file, "r", encoding="utf-8") as f:
        content = f.read()

    if f"อัพเดท: {date_str}" in content:
        log(f"✅ วันนี้ ({date_str}) อัพเดทแล้ว — ข้ามไป", log_file)
        return

    shares = load_shares()
    log(f"🔍 ดึงราคา + ข่าว {len(symbols)} ตัว...", log_file)

    usd_thb = get_usd_thb()
    data    = get_data(symbols)
    section = build_section(data, shares, symbols, date_str, usd_thb)

    with open(pf_file, "a", encoding="utf-8") as f:
        f.write(section)

    log(f"✅ อัพเดท {date_str} เรียบร้อย! (USD/THB={usd_thb})", log_file)

if __name__ == "__main__":
    main()
