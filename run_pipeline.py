"""CLI.  python run_pipeline.py demo | generate | run | next-day | report | reset"""
import argparse
import logging
import shutil
import sys

from pipeline import generate as gen
from pipeline.config import DB_PATH, RAW_DIR
from pipeline.quality import DataQualityError
from pipeline.report import print_report
from pipeline.run import run_pipeline


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Retail ELT pipeline")
    ap.add_argument("command", choices=["demo", "generate", "run", "next-day", "report", "reset"])
    ap.add_argument("--days", type=int, default=10, help="days of raw data for 'generate'/'demo'")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")

    def reset():
        shutil.rmtree(RAW_DIR, ignore_errors=True)
        DB_PATH.unlink(missing_ok=True)

    try:
        if args.command == "reset":
            reset()
        elif args.command == "generate":
            gen.generate(RAW_DIR, days=args.days)
            print(f"Raw data written to {RAW_DIR}")
        elif args.command == "next-day":
            print("New delivery:", gen.add_day(RAW_DIR).name)
        elif args.command == "run":
            run_pipeline()
        elif args.command == "report":
            print_report(DB_PATH)
        elif args.command == "demo":
            reset()
            gen.generate(RAW_DIR, days=args.days)
            run_pipeline()
            print_report(DB_PATH)
    except DataQualityError:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
