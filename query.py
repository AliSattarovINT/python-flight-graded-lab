"""Filter, sort and limit flight query results."""

import math

from validator import RECORD_KEYS, parse_datetime

#Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!
STRING_FILTERS = ("flight_id", "origin", "destination")
DATE_FILTERS = ("departure_datetime", "arrival_datetime")
NUMBER_FILTERS = ("price", "min_price")
ALLOWED_KEYS = set(STRING_FILTERS + DATE_FILTERS + NUMBER_FILTERS + ("sort_by", "order", "limit"))


def valid_query(query: dict) -> bool:
    if not isinstance(query, dict) or not set(query).issubset(ALLOWED_KEYS):
        return False
    for key, value in query.items():
        if key in STRING_FILTERS:
            if not isinstance(value, str):
                return False
        elif key in DATE_FILTERS:
            if not isinstance(value, str) or parse_datetime(value) is None:
                return False
        elif key in NUMBER_FILTERS:
            # Python treats bool as int, so we reject it as a price.
            if type(value) not in (int, float):
                return False
            if isinstance(value, float) and not math.isfinite(value):
                return False
        elif key == "sort_by":
            if not isinstance(value, str) or value not in RECORD_KEYS:
                return False
        elif key == "order":
            if value not in ("asc", "desc") or "sort_by" not in query:
                return False
        elif key == "limit":
            if type(value) is not int or value < 0:
                return False
    return True


def matches_query(record: dict, query: dict) -> bool:
    for key in STRING_FILTERS:
        if key in query and record[key] != query[key]:
            return False
    # we keep date strings in the same format, so we can sort them by date.
    if "departure_datetime" in query and record["departure_datetime"] < query["departure_datetime"]:
        return False
    if "arrival_datetime" in query and record["arrival_datetime"] > query["arrival_datetime"]:
        return False
    if "price" in query and record["price"] > query["price"]:
        return False
    if "min_price" in query and record["price"] < query["min_price"]:
        return False
    return True

#σχεδόν!! Kardia mou do check LSO this, i cheked it a coupl;e time, efxaristos poliiiii

def run_query(db: list[dict], query: dict) -> dict:
    if not valid_query(query):
        return {"query": query, "error": "INVALID_QUERY", "matches": []}
    matches = [record for record in db if matches_query(record, query)]
    if "sort_by" in query:
        matches.sort(key=lambda record: record[query["sort_by"]],
                     reverse=query.get("order", "asc") == "desc")
    if "limit" in query:
        matches = matches[:query["limit"]]
    return {"query": query, "matches": matches}
#Ali Sattarov - 251ADB063
#Dont copy my code!!!!!!

def run_queries(db: list[dict], queries: dict | list) -> list[dict]:
    if isinstance(queries, dict):
        queries = [queries]
    if not isinstance(queries, list) or any(not isinstance(query, dict) for query in queries):
        raise ValueError("queries must be an object or an array of objects")
    return [run_query(db, query) for query in queries]
