"""Validate flight rows and convert them into database records."""

import math
import re
from datetime import datetime
#Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!
RECORD_KEYS = (
    "flight_id", "origin", "destination",
    "departure_datetime", "arrival_datetime", "price",
)
DATETIME_FORMAT = "%Y-%m-%d %H:%M"


def parse_datetime(value: str) -> datetime | None:
    """Check both the exact format and the calendar date."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}", value):
        return None
    try:
        return datetime.strptime(value, DATETIME_FORMAT)
    except ValueError:
        return None


def load_airports(path: str) -> set[str]:
    airports = set()
    with open(path, encoding="utf-8") as source:
        for line in source:
            code = line.strip()
            if code and not code.startswith("#"):
                airports.add(code)
    return airports

#Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!`
#glikia mou σχεδόν finished wait!!!!!!
def validate_row(fields: list[str], airports: set[str]) -> str | None:
    """Return the first validation error, following the required order."""
    if len(fields) != 6:
        return "WRONG_FIELD_COUNT"
    values = [field.strip() for field in fields]
    if any(value == "" for value in values):
        return "MISSING_FIELD"
    flight_id, origin, destination, departure, arrival, price_text = values
    if not re.fullmatch(r"[A-Za-z0-9]{2,8}", flight_id):
        return "INVALID_FLIGHT_ID"
    if not re.fullmatch(r"[A-Z]{3}", origin) or origin not in airports:
        return "INVALID_ORIGIN"
    if not re.fullmatch(r"[A-Z]{3}", destination) or destination not in airports:
        return "INVALID_DESTINATION"
    if origin == destination:
        return "SAME_ORIGIN_DESTINATION"
    departure_time = parse_datetime(departure)
    if departure_time is None:
        return "INVALID_DEPARTURE"
    arrival_time = parse_datetime(arrival)
    if arrival_time is None:
        return "INVALID_ARRIVAL"
    if arrival_time <= departure_time:
        return "ARRIVAL_NOT_AFTER_DEPARTURE"
    try:
        price = float(price_text)
    except ValueError:
        return "INVALID_PRICE"
    if not math.isfinite(price):
        return "INVALID_PRICE"
    if price <= 0:
        return "NON_POSITIVE_PRICE"
    return None

#σχεδόν!! Kardia mou do check LSO this, i cheked it, efxaristos poliiiii
def to_record(fields: list[str]) -> dict:
    values = [field.strip() for field in fields]
    record = dict(zip(RECORD_KEYS, values))
    record["price"] = float(values[5])
    return record
