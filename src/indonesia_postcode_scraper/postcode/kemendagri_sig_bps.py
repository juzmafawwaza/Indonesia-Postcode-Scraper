import requests
import csv
import time
import sys
import logging
import json
from typing import List, Dict, Optional
from pathlib import Path

# Konfigurasi logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parents[3]
OUTPUT_DIR = ROOT_DIR / "data" / "output" / "postcode" / "kemendagri_sig_bps"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://sig.bps.go.id"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
    "Referer": "https://sig.bps.go.id/bridging-kode/index",
    "Connection": "keep-alive",
}

session = requests.Session()
session.headers.update(HEADERS)


def warmup_session() -> None:
    """Kunjungi halaman utama untuk mendapatkan cookie awal."""
    try:
        logger.info("Mengunjungi halaman utama untuk mendapatkan cookie...")
        resp_main = session.get("https://sig.bps.go.id/bridging-kode/index", timeout=30)
        logger.info(f"Status halaman utama: {resp_main.status_code}")
        logger.info(f"Cookie setelah kunjungan: {session.cookies.get_dict()}")
    except Exception as e:
        logger.error(f"Gagal mengakses halaman utama: {e}")
        sys.exit(1)

def get_json(endpoint: str, params: Optional[Dict] = None) -> List[Dict]:
    """Mengambil JSON dari endpoint dengan logging."""
    url = BASE_URL + endpoint
    try:
        logger.info(f"Memanggil GET {url}")
        if params:
            logger.debug(f"Parameter: {params}")
        resp = session.get(url, params=params, timeout=30)
        logger.info(f"Status code: {resp.status_code}")
        logger.debug(f"Response headers: {resp.headers}")
        
        # Cek apakah response berupa JSON
        content_type = resp.headers.get('content-type', '')
        if 'application/json' not in content_type:
            logger.warning(f"Content-Type bukan JSON: {content_type}")
            preview = resp.text[:500]
            logger.warning(f"Preview response: {preview}")
            # Coba tetap parse sebagai JSON jika mungkin
            try:
                return resp.json()
            except:
                logger.error("Response bukan JSON yang valid.")
                return []
        else:
            data = resp.json()
            logger.info(f"Berhasil mendapatkan JSON dengan {len(data)} item.")
            return data
    except requests.exceptions.RequestException as e:
        logger.error(f"Request error: {e}")
        return []
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        logger.error(f"Response teks: {resp.text[:500]}")
        return []

def get_periode_terbaru() -> Optional[str]:
    """Mendapatkan kode periode terbaru."""
    logger.info("Mengambil daftar periode...")
    data = get_json("/rest-drop-down/getperiode")
    if not data:
        logger.error("Tidak ada data periode.")
        return None
    
    # Cari "2025 Semester 2"
    for item in data:
        nama = item.get("nama", "")
        if "2025 Semester 2" in nama:
            kode = item.get("kode")
            logger.info(f"Menemukan periode '2025 Semester 2' dengan kode {kode}")
            return kode
    
    # Fallback: ambil kode numerik terbesar
    try:
        max_kode = max(int(item["kode"]) for item in data if item.get("kode"))
        logger.info(f"Tidak menemukan 2025 Semester 2, menggunakan kode terbesar: {max_kode}")
        return str(max_kode)
    except:
        kode_terakhir = data[-1].get("kode") if data else None
        logger.info(f"Menggunakan kode terakhir: {kode_terakhir}")
        return kode_terakhir

def get_daerah(level: str, parent: Optional[str] = None, periode: Optional[str] = None) -> List[Dict]:
    """Mengambil daftar wilayah (provinsi/kab/kec)."""
    params = {"level": level}
    if periode:
        params["periode_merge"] = periode
    if parent:
        params["parent"] = parent
    logger.info(f"Mengambil daftar {level} dengan parent={parent}, periode={periode}")
    data = get_json("/rest-drop-down/getwilayah", params)
    if data:
        logger.info(f"Mendapat {len(data)} {level}")
    else:
        logger.warning(f"Tidak ada data {level} untuk parent {parent}")
    return data

def get_data_desa(parent_kec: str, periode: str) -> List[Dict]:
    """Mengambil data relasi desa."""
    params = {"level": "desa", "parent": parent_kec, "periode_merge": periode}
    logger.info(f"Mengambil data desa untuk kecamatan {parent_kec}")
    data = get_json("/rest-bridging/getwilayah", params)
    if data:
        logger.info(f"Mendapat {len(data)} desa")
    else:
        logger.warning(f"Tidak ada data desa untuk kecamatan {parent_kec}")
    return data

def main(provinsi_kode: Optional[str] = None, kab_kode: Optional[str] = None, kec_kode: Optional[str] = None):
    logger.info("=== MEMULAI PROSES SCRAPING ===")
    warmup_session()
    
    # 1. Dapatkan periode
    periode = get_periode_terbaru()
    if not periode:
        logger.error("Gagal menentukan periode. Keluar.")
        sys.exit(1)
    logger.info(f"Menggunakan periode: {periode}")
    
    # 2. Dapatkan daftar provinsi
    if provinsi_kode:
        provinsi_list = [{"kode": provinsi_kode, "nama": "Provinsi tertentu"}]
        logger.info(f"Menggunakan provinsi tertentu: {provinsi_kode}")
    else:
        provinsi_list = get_daerah("provinsi", periode=periode)
        if not provinsi_list:
            logger.error("Tidak ada data provinsi. Keluar.")
            return
    
    # Siapkan CSV
    filename = OUTPUT_DIR / f"kode_relasi_{periode}.csv"
    logger.info(f"Membuka file {filename} untuk menulis...")
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Kode Kemendagri", "Kelurahan", "Kecamatan", "Kota/Kab", "Provinsi"])
        total_baris = 0
        
        for idx_prov, prov in enumerate(provinsi_list, 1):
            kode_prov = prov["kode"]
            nama_prov = prov.get("nama", f"Provinsi {kode_prov}")
            logger.info(f"=== Proses provinsi {idx_prov}/{len(provinsi_list)}: {nama_prov} ({kode_prov}) ===")
            
            # Dapatkan kabupaten
            if kab_kode and provinsi_kode:
                kab_list = [{"kode": kab_kode, "nama": "Kab/Kota tertentu"}]
                logger.info(f"Menggunakan kabupaten tertentu: {kab_kode}")
            else:
                kab_list = get_daerah("kabupaten", parent=kode_prov, periode=periode)
                if not kab_list:
                    logger.warning(f"Tidak ada kabupaten untuk provinsi {kode_prov}, lanjut ke provinsi berikutnya.")
                    continue
            
            for idx_kab, kab in enumerate(kab_list, 1):
                kode_kab = kab["kode"]
                nama_kab = kab.get("nama", f"Kab/Kota {kode_kab}")
                logger.info(f"  --- Kabupaten {idx_kab}/{len(kab_list)}: {nama_kab} ({kode_kab}) ---")
                
                # Dapatkan kecamatan
                if kec_kode and kab_kode:
                    kec_list = [{"kode": kec_kode, "nama": "Kecamatan tertentu"}]
                    logger.info(f"Menggunakan kecamatan tertentu: {kec_kode}")
                else:
                    kec_list = get_daerah("kecamatan", parent=kode_kab, periode=periode)
                    if not kec_list:
                        logger.warning(f"Tidak ada kecamatan untuk kabupaten {kode_kab}, lanjut ke kabupaten berikutnya.")
                        continue
                
                for idx_kec, kec in enumerate(kec_list, 1):
                    kode_kec = kec["kode"]
                    nama_kec = kec.get("nama", f"Kecamatan {kode_kec}")
                    logger.info(f"    >> Kecamatan {idx_kec}/{len(kec_list)}: {nama_kec} ({kode_kec})")
                    
                    # Ambil data desa
                    desa_data = get_data_desa(kode_kec, periode)
                    if not desa_data:
                        logger.warning(f"Tidak ada data desa untuk kecamatan {kode_kec}, lanjut ke kecamatan berikutnya.")
                        continue
                    
                    for item in desa_data:
                        kode_dagri = item.get("kode_dagri", "")
                        nama_dagri = item.get("nama_dagri", "")
                        writer.writerow([kode_dagri, nama_dagri, nama_kec, nama_kab, nama_prov])
                        total_baris += 1
                    
                    logger.info(f"      Menulis {len(desa_data)} baris untuk kecamatan {nama_kec}")
                    time.sleep(0.2)  # jeda agar tidak terlalu cepat
    
    logger.info(f"=== SELESAI ===")
    logger.info(f"Total baris yang ditulis: {total_baris}")
    logger.info(f"Data disimpan di {filename}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Scrape data relasi BPS-Kemendagri dengan logging")
    parser.add_argument("--provinsi", help="Kode provinsi (opsional)")
    parser.add_argument("--kabupaten", help="Kode kabupaten/kota (opsional)")
    parser.add_argument("--kecamatan", help="Kode kecamatan (opsional)")
    parser.add_argument("--debug", action="store_true", help="Aktifkan debug logging")
    args = parser.parse_args()
    
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Debug mode aktif")
    
    main(args.provinsi, args.kabupaten, args.kecamatan)
