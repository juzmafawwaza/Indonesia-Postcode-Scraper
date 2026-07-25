# Indonesia Postcode Scraper

Python scrapers for Indonesian postcodes and Kemendagri/SIG BPS administrative area reference data.

| Source | Module | Default output |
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

## Usage

Use the CLI launcher:

```powershell
indonesia-postcode-scraper kodepos
indonesia-postcode-scraper kemendagri
```

Kemendagri/SIG BPS filter examples:

```powershell
indonesia-postcode-scraper kemendagri --provinsi 31
indonesia-postcode-scraper kemendagri --provinsi 31 --kabupaten 3171
indonesia-postcode-scraper kemendagri --provinsi 31 --kabupaten 3171 --kecamatan 317101
```

Or run each Python module directly:

```powershell
python -m indonesia_postcode_scraper.postcode.pos_indonesia
python -m indonesia_postcode_scraper.postcode.kemendagri_sig_bps
```

## Notes

- The `data/output/` and `logs/` folders are ignored by Git so large scraping results are not committed.
- The Pos Indonesia scraper uses `requests` and `beautifulsoup4`.
- The Kemendagri/SIG BPS scraper reads JSON data from public SIG BPS endpoints.
- Source websites may change their HTML/API structure over time, so parsers may need updates if outputs become empty.

## Publish To GitHub

After creating an empty GitHub repository:

```powershell
git remote add origin https://github.com/juzmafawwaza/Indonesia-Postcode-Scraper.git
git push -u origin main
```
