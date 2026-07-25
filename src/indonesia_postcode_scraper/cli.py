import argparse
import subprocess
import sys


COMMANDS = {
    "kemendagri": "indonesia_postcode_scraper.postcode.kemendagri_sig_bps",
    "kodepos": "indonesia_postcode_scraper.postcode.pos_indonesia",
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="indonesia-postcode-scraper",
        description="Run one of the Indonesian postcode or administrative-code scrapers.",
    )
    parser.add_argument("command", choices=sorted(COMMANDS))
    args, extra_args = parser.parse_known_args(argv)

    module = COMMANDS[args.command]
    return subprocess.call([sys.executable, "-m", module, *extra_args])


if __name__ == "__main__":
    raise SystemExit(main())
