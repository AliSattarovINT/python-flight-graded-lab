"""Command-line flight schedule parser and query tool."""

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
#Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!
from csv_loader import parse_files
from query import run_queries
from validator import load_airports
#sto anglika re fille
STUDENT_ID = "251ADB063"
FIRST_NAME = "Ali"
LAST_NAME = "Sattarov"


def read_json(path: str):
    with open(path, encoding="utf-8") as source:
        return json.load(source)


def write_json(path: Path, data) -> None:
    with path.open("w", encoding="utf-8") as output:
        json.dump(data, output, ensure_ascii=False, indent=2)
        output.write("\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate flight schedules and query a flight database.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("-i", metavar="FILE", help="parse one CSV file")
    source.add_argument("-d", metavar="FOLDER", help="parse CSV files in filename order")
    source.add_argument("-j", metavar="FILE", help="load a JSON database")
    parser.add_argument("-a", metavar="FILE", help="airport code list")
    parser.add_argument("-o", metavar="FILE", help="database output (default db.json)")
    parser.add_argument("-q", metavar="FILE", help="JSON queries")
    parser.add_argument("-r", metavar="FOLDER", default=".", help="response output folder")
    try:
        args = parser.parse_args(argv)
        if args.j is None and args.a is None:
            parser.error("-a is required with -i or -d")
        if args.j is not None and args.o is not None:
            parser.error("-o cannot be used with -j")
    except SystemExit as error:
        return error.code

    logger = logging.getLogger("flight_parser")
    handler = None
    try:
        if args.j is not None:
            db = read_json(args.j)
            if not isinstance(db, list) or any(not isinstance(record, dict) for record in db):
                raise ValueError("database must be a JSON array of objects")
        else:
            output_path = Path(args.o if args.o is not None else "db.json")
            handler = logging.FileHandler(output_path.parent / "errors.log", mode="w", encoding="utf-8")
            handler.setFormatter(logging.Formatter(
                "%(asctime)s %(levelname)s %(message)s", datefmt="%Y-%m-%d %H:%M:%S"))
            logger.setLevel(logging.INFO)
            logger.addHandler(handler)
            airports = load_airports(args.a)
            if args.i is not None:
                paths = [args.i]
            else:
                folder = Path(args.d)
                paths = [str(path) for path in sorted(folder.iterdir())
                         if path.name.endswith(".csv") and path.is_file()]
                if not paths:
                    raise ValueError("input folder contains no CSV files")
            db, errors = parse_files(paths, airports)
            for message in errors:
                logger.warning(message)
            write_json(output_path, db)
            print(f"Saved {len(db)} flights with {len(errors)} invalid rows.")
#Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!
        if args.q is not None:
            queries = read_json(args.q)
            responses = run_queries(db, queries)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            filename = f"response_{STUDENT_ID}_{FIRST_NAME}_{LAST_NAME}_{timestamp}.json"
            write_json(Path(args.r) / filename, responses)
            print(f"Saved results for {len(responses)} queries.")
        return 0
        #Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!
    except (OSError, ValueError, UnicodeError, OverflowError, RecursionError) as error:
        message = " ".join(str(error).splitlines())
        print(f"Error: {message}", file=sys.stderr)
        return 1
    finally:
        # we can call main a few times in the same Python proses.
        if handler is not None:
            logger.removeHandler(handler)
            handler.close()


if __name__ == "__main__":
    sys.exit(main())
#Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!