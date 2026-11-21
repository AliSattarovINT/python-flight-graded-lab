"""Read schedule files in order and collect validation errors."""

import csv
from pathlib import Path

from validator import to_record, validate_row
#Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!

def parse_files(paths: list[str], airports: set[str]) -> tuple[list[dict], list[str]]:
    records = []
    errors = []
    seen = set()
    for path in paths:
        with open(path, encoding="utf-8", newline="") as source:
            next(source, None)
            # we count raw linees and include skipped komments too.
            for line_number, line in enumerate(source, start=2):
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                try:
                    fields = next(csv.reader([line]))
                    error = validate_row(fields, airports)
                except csv.Error:
                    fields = []
                    error = "WRONG_FIELD_COUNT"
                if error is None:
                    record = to_record(fields)
                    key = (record["flight_id"], record["departure_datetime"])
                    if key in seen:
                        error = "DUPLICATE_FLIGHT"
                    else:
                        seen.add(key)
                        records.append(record)
                if error is not None:
                    original = line.rstrip("\r\n")
                    errors.append(f"{Path(path).name}:{line_number}: {error} | {original}")
    return records, errors
#Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!