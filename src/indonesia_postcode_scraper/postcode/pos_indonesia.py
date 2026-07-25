"""
Scraper Kode Pos Indonesia — kodepos.posindonesia.co.id
========================================================
Endpoint : POST https://kodepos.posindonesia.co.id/CariKodepos
Strategi : Search digit pertama "1" s/d "9" = hanya 9 requests!
           Server mengembalikan SEMUA hasil sekaligus (tanpa batas)
Target   : ~83.761 kelurahan
Waktu    : < 2 menit
Output   : kodepos_indonesia.csv

Instalasi:
    pip install requests beautifulsoup4

Jalankan:
    python scraper_kodepos.py
"""

import requests
import csv
import time
import os
from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path

ROOT_DIR   = Path(__file__).resolve().parents[3]
OUTPUT_DIR = ROOT_DIR / "data" / "output" / "postcode" / "pos_indonesia"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ENDPOINT   = "https://kodepos.posindonesia.co.id/CariKodepos"
OUTPUT_CSV = str(OUTPUT_DIR / "kodepos_indonesia.csv")
DELAY      = 2.0  # jeda antar request

HEADERS = {
    "User-Agent"  : "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer"     : "https://kodepos.posindonesia.co.id/",
    "Content-Type": "application/x-www-form-urlencoded",
    "Origin"      : "https://kodepos.posindonesia.co.id",
    "Accept"      : "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
}

FIELDNAMES = ["kode_pos", "kelurahan", "kecamatan", "kabupaten_kota", "provinsi"]


def parse_tabel(html: str) -> list:
    soup = BeautifulSoup(html, "html.parser")
    tabel = soup.find("table", {"id": "list-data"})
    if not tabel:
        return []
    hasil = []
    for tr in tabel.select("tbody tr"):
        tds = tr.find_all("td")
        if len(tds) < 6:
            continue
        kode = tds[1].get_text(strip=True)
        if not kode.isdigit() or len(kode) != 5:
            continue
        hasil.append({
            "kode_pos"      : kode,
            "kelurahan"     : tds[2].get_text(strip=True),
            "kecamatan"     : tds[3].get_text(strip=True),
            "kabupaten_kota": tds[4].get_text(strip=True),
            "provinsi"      : tds[5].get_text(strip=True),
        })
    return hasil


def fetch(keyword: str, sesi: requests.Session, retries: int = 3) -> list:
    for attempt in range(1, retries + 1):
        try:
            resp = sesi.post(
                ENDPOINT,
                data={"kodepos": keyword},
                headers=HEADERS,
                timeout=60,
            )
            resp.raise_for_status()
            return parse_tabel(resp.text)
        except Exception as e:
            print(f"\n    [!] Attempt {attempt}/{retries} gagal: {e}")
            time.sleep(5 * attempt)
    return []


def main():
    print("=" * 60)
    print("  Scraper Kode Pos Indonesia — kodepos.posindonesia.co.id")
    print("=" * 60)
    print(f"  Strategi : 9 requests (digit '1' s/d '9')")
    print(f"  Output   : {OUTPUT_CSV}")
    print(f"  Target   : ~83.761 kelurahan\n")

    seen        = set()
    total_baris = 0
    total_duplik = 0
    sesi        = requests.Session()
    start       = datetime.now()

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()

        for digit in range(1, 10):
            keyword = str(digit)
            print(f"[{digit}/9] Mencari prefix '{keyword}' ...", end=" ", flush=True)

            baris = fetch(keyword, sesi)

            ditulis = 0
            for b in baris:
                key = (
                    b["kode_pos"],
                    b["kelurahan"],
                    b["kecamatan"],
                    b["kabupaten_kota"],
                    b["provinsi"]
                )

                if key in seen:
                    total_duplik += 1
                    continue

                seen.add(key)
                writer.writerow(b)
                ditulis += 1

            total_baris += ditulis
            print(f"{ditulis:>6,} baris  (total: {total_baris:,})")

            if digit < 9:
                time.sleep(DELAY)

    elapsed = (datetime.now() - start).seconds
    print("\n" + "=" * 60)
    print(f"  SELESAI dalam {elapsed//60}m {elapsed%60}s!")
    print(f"  Total baris ditulis : {total_baris:,}")
    print(f"  Duplikat dibuang    : {total_duplik:,}")
    print(f"  File output         : {os.path.abspath(OUTPUT_CSV)}")
    print("=" * 60)

    print("\n  Preview 5 baris pertama:")
    print(f"  {'KODEPOS':<8} {'KELURAHAN':<22} {'KECAMATAN':<20} {'KAB/KOTA':<28} PROVINSI")
    print("  " + "-" * 100)
    with open(OUTPUT_CSV, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for j, row in enumerate(reader):
            if j >= 5:
                break
            print(f"  {row['kode_pos']:<8} {row['kelurahan']:<22} {row['kecamatan']:<20} "
                  f"{row['kabupaten_kota']:<28} {row['provinsi']}")


if __name__ == "__main__":
    main()
