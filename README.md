# 📈 Portfolio Daily Updater

อัพเดทราคาหุ้นลง Markdown อัตโนมัติทุกครั้งที่เปิดเครื่อง  
ดึงข้อมูลจาก Yahoo Finance — ไม่มีค่าใช้จ่าย ไม่ต้องมี API key

---

## ✅ ต้องการ

- Python 3.8+
- Internet connection

---

## 🚀 วิธีติดตั้ง

### 1. Clone หรือดาวน์โหลด repo นี้

```bash
git clone https://github.com/YOUR_USERNAME/portfolio-tracker.git
cd portfolio-tracker
```

### 2. ติดตั้ง dependency

```bash
pip install yfinance
```

### 3. ตั้งค่าหุ้นที่ถือ

**แก้ `config.json`** — ใส่ symbol หุ้นที่ต้องการติดตาม:

```json
{
  "symbols": ["AAPL", "MSFT", "NVDA"],
  "portfolio_file": "portfolio.md",
  "shares_file": "shares.json",
  "log_file": "update_log.txt"
}
```

**แก้ `shares.json`** — ใส่จำนวนหุ้นที่ถือแต่ละตัว:

```json
{
  "AAPL": 10.5,
  "MSFT": 3.0,
  "NVDA": 2.25
}
```

> จำนวนหุ้นเป็นทศนิยมได้ (fractional shares)

**แก้ `portfolio.md`** — ใส่ข้อมูลพอร์ตเริ่มต้นของคุณในตารางด้านบน

---

## ▶️ รันครั้งแรก

```bash
python update_portfolio.py
```

ดูผลได้ที่ `portfolio.md`

---

## ⏰ ตั้งให้รันอัตโนมัติทุกครั้งที่เปิดเครื่อง (Windows)

```
คลิกขวาที่ setup_task.ps1 → Run with PowerShell
```

ระบบจะเพิ่ม Task Scheduler ให้อัตโนมัติ  
ไม่ต้องรันเองอีก — เปิดเครื่องแล้วดู `portfolio.md` ได้เลย

---

## 📁 โครงสร้างไฟล์

```
portfolio-tracker/
├── config.json          ← ตั้งค่า symbols และ path
├── shares.json          ← จำนวนหุ้นที่ถือ
├── portfolio.md         ← รายงานที่ update ทุกวัน
├── update_portfolio.py  ← script หลัก
├── run_update.bat       ← รันด้วย double-click
└── setup_task.ps1       ← ตั้ง Task Scheduler (ทำครั้งเดียว)
```

---

## 📊 ตัวอย่างผลลัพธ์

```
## อัพเดท: 14 พ.ค. 2569 เวลา 09:00 น.

> มูลค่ารวม: $5,230.00 USD (฿169,041)  |  USD/THB ≈ 32.32  |  Yahoo Finance

| # | Symbol | หุ้น  | ราคา (USD) | มูลค่า (USD) | มูลค่า (THB) | วันนี้ ($) | วันนี้ (%) |   |
|--:|:------:|------:|-----------:|-------------:|-------------:|-----------:|-----------:|:-:|
| 1 | AAPL   | 10.50 |   $196.45  |   $2,062.73  |    ฿66,669   |     +1.23  |    +0.63%  | 📈 |
| 2 | MSFT   |  3.00 |   $415.20  |   $1,245.60  |    ฿40,258   |     -2.10  |    -0.50%  | 📉 |

### สาเหตุการเคลื่อนไหวราคาวันนี้

- **AAPL** (+0.63%)
  - Apple announces new AI features for iPhone
  - ...
```

---

## ⚙️ ปรับแต่งเพิ่มเติม

- **เพิ่ม/ลดหุ้น**: แก้ `config.json` (symbols) และ `shares.json`
- **เปลี่ยนจำนวนหุ้น**: แก้ `shares.json` อย่างเดียว
- **รันแมนวล**: `python update_portfolio.py` หรือ double-click `run_update.bat`
- **ดู log**: เปิด `update_log.txt`

---

## 📝 หมายเหตุ

- ข้อมูลราคาจาก Yahoo Finance (free, ไม่ต้อง API key)
- อัพเดทวันละครั้ง — ถ้ารันซ้ำในวันเดียวกันจะ skip อัตโนมัติ
- ราคาเป็น **closing price** ของวันทำการล่าสุด
- `update_log.txt` ไม่ถูก upload ขึ้น GitHub (.gitignore)
