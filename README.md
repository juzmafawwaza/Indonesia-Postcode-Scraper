# Indonesia Postcode Scraper

Scraper kode pos Indonesia dan data relasi wilayah Kemendagri/SIG BPS.

| Sumber | Module | Output default |
| --- | --- | --- |
| Pos Indonesia | `indonesia_postcode_scraper.postcode.pos_indonesia` | `data/output/postcode/pos_indonesia/kodepos_indonesia.csv` |
| Kemendagri SIG BPS | `indonesia_postcode_scraper.postcode.kemendagri_sig_bps` | `data/output/postcode/kemendagri_sig_bps/kode_relasi_*.csv` |

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

## Cara Menjalankan

Pakai launcher:

```powershell
indonesia-postcode-scraper kodepos
indonesia-postcode-scraper kemendagri
```

Contoh filter Kemendagri/SIG BPS:

```powershell
indonesia-postcode-scraper kemendagri --provinsi 31
indonesia-postcode-scraper kemendagri --provinsi 31 --kabupaten 3171
indonesia-postcode-scraper kemendagri --provinsi 31 --kabupaten 3171 --kecamatan 317101
```

Atau langsung dengan module Python:

```powershell
python -m indonesia_postcode_scraper.postcode.pos_indonesia
python -m indonesia_postcode_scraper.postcode.kemendagri_sig_bps
```

## Catatan

- Folder `data/output/` dan `logs/` diabaikan Git agar hasil scraping besar tidak ikut masuk repository.
- Scraper Pos Indonesia memakai `requests` dan `beautifulsoup4`.
- Scraper Kemendagri/SIG BPS mengambil data JSON dari endpoint publik SIG BPS.
- Struktur situs/API dapat berubah sewaktu-waktu, jadi parser mungkin perlu disesuaikan kalau output kosong.

## Publish Ke GitHub

Setelah repository kosong dibuat di GitHub:

```powershell
git remote add origin https://github.com/juzmafawwaza/Indonesia-Postcode-Scraper.git
git push -u origin main
```
