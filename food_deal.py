"""Local, on-demand deal journal and transparent ranking."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_WEIGHTS = {"savings": 30, "confidence": 25, "fit": 20, "convenience": 15, "quality": 10}
STATUSES = {"verified", "advertised", "lead", "regular"}


def connect(path):
    db = sqlite3.connect(Path(path))
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS deals (
            id INTEGER PRIMARY KEY, business TEXT NOT NULL, location TEXT NOT NULL,
            title TEXT NOT NULL, category TEXT NOT NULL DEFAULT 'restaurant',
            cuisine TEXT, distance_miles REAL,
            advertised_price REAL, regular_price REAL, currency TEXT NOT NULL DEFAULT 'USD',
            starts_at TEXT, ends_at TEXT, hours TEXT, restrictions TEXT,
            source_url TEXT NOT NULL, status TEXT NOT NULL,
            verified_at TEXT, fit REAL, convenience REAL, quality REAL,
            notes TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS businesses (name TEXT PRIMARY KEY, disposition TEXT NOT NULL
            CHECK (disposition IN ('favorite','excluded')));
    """)
    db.commit()
    return db


def set_preferences(db, data):
    weights = data.get("weights", DEFAULT_WEIGHTS)
    if set(weights) != set(DEFAULT_WEIGHTS) or any(not isinstance(v, (int, float)) or isinstance(v, bool) or v < 0 for v in weights.values()) or sum(weights.values()) <= 0:
        raise ValueError("Weights must contain five nonnegative numbers with a positive total")
    for key in ("max_budget", "max_distance_miles"):
        if key in data and data[key] is not None and (not isinstance(data[key], (int, float)) or isinstance(data[key], bool) or data[key] < 0):
            raise ValueError(f"{key} must be nonnegative")
    if "cuisines" in data and (not isinstance(data["cuisines"], list) or any(not isinstance(c, str) for c in data["cuisines"])):
        raise ValueError("cuisines must be a list of names")
    for key in ("weights", "cuisines", "max_budget", "max_distance_miles"):
        if key in data:
            db.execute("INSERT INTO preferences(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, json.dumps(data[key])))
    db.commit()


def get_preferences(db):
    result = {"weights": DEFAULT_WEIGHTS.copy(), "cuisines": [], "max_budget": None, "max_distance_miles": None}
    for row in db.execute("SELECT key,value FROM preferences"):
        result[row["key"]] = json.loads(row["value"])
    result["favorites"] = [r["name"] for r in db.execute("SELECT name FROM businesses WHERE disposition='favorite' ORDER BY name")]
    result["excluded"] = [r["name"] for r in db.execute("SELECT name FROM businesses WHERE disposition='excluded' ORDER BY name")]
    return result


def set_business(db, name, disposition):
    if disposition not in ("favorite", "excluded", "clear") or not isinstance(name, str) or not name.strip():
        raise ValueError("Valid business and disposition required")
    name = name.strip()
    if disposition == "clear":
        db.execute("DELETE FROM businesses WHERE name=? COLLATE NOCASE", (name,))
    else:
        db.execute("INSERT INTO businesses(name,disposition) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET disposition=excluded.disposition", (name, disposition))
    db.commit()


def add_deal(db, data):
    required = ("business", "location", "title", "category", "source_url", "status")
    if any(not isinstance(data.get(k), str) or not data[k].strip() for k in required):
        raise ValueError("Business, location, title, category, source URL, and status are required")
    if data["status"] not in STATUSES:
        raise ValueError("Unknown evidence status")
    if not data["source_url"].startswith(("https://", "http://")):
        raise ValueError("Source must be an HTTP(S) URL")
    for key in ("advertised_price", "regular_price", "distance_miles", "fit", "convenience", "quality"):
        value = data.get(key)
        if value is not None and (not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0):
            raise ValueError(f"{key} must be a nonnegative number")
    for key in ("fit", "convenience", "quality"):
        if data.get(key) is not None and data[key] > 1:
            raise ValueError(f"{key} must be between 0 and 1")
    for key in ("starts_at", "ends_at", "verified_at"):
        if data.get(key):
            datetime.fromisoformat(data[key].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc).isoformat()
    fields = ("business", "location", "title", "category", "cuisine", "distance_miles", "advertised_price", "regular_price", "currency", "starts_at", "ends_at", "hours", "restrictions", "source_url", "status", "verified_at", "fit", "convenience", "quality", "notes", "created_at")
    values = [data.get(k, "USD" if k == "currency" else now if k == "created_at" else None) for k in fields]
    cur = db.execute(f"INSERT INTO deals({','.join(fields)}) VALUES({','.join('?' for _ in fields)})", values)
    db.commit()
    return cur.lastrowid


def score_deal(deal, weights, now=None):
    """Return score and whether the record can be shown as a current verified offer.

    Unknown factors are zero. A score never upgrades evidence status.
    """
    now = now or datetime.now(timezone.utc)
    total_weight = sum(weights.values())
    if total_weight <= 0:
        raise ValueError("Weight total must be positive")
    price, regular = deal.get("advertised_price"), deal.get("regular_price")
    savings = max(0, min(1, (regular - price) / regular)) if price is not None and regular and regular > 0 else 0
    confidence = {"verified": 1, "advertised": .55, "lead": .15, "regular": 0}.get(deal.get("status"), 0)
    factors = {"savings": savings, "confidence": confidence, "fit": deal.get("fit") or 0, "convenience": deal.get("convenience") or 0, "quality": deal.get("quality") or 0}
    score = round(100 * sum(weights[k] * factors[k] for k in weights) / total_weight, 1)
    expired = False
    if deal.get("ends_at"):
        end = datetime.fromisoformat(deal["ends_at"].replace("Z", "+00:00"))
        expired = end < now if end.tzinfo else end < now.replace(tzinfo=None)
    return {"score": score, "factors": factors, "expired": expired, "verified_record": deal.get("status") == "verified" and not expired}


def list_deals(db, include_expired=False):
    prefs = get_preferences(db)
    excluded = {name.casefold() for name in prefs["excluded"]}
    favorites = {name.casefold() for name in prefs["favorites"]}
    cuisines = {c.casefold() for c in prefs["cuisines"]}
    rows = []
    for row in db.execute("SELECT * FROM deals ORDER BY created_at DESC"):
        deal = dict(row)
        if deal["business"].casefold() in excluded:
            continue
        if prefs["max_budget"] is not None and deal["advertised_price"] is not None and deal["advertised_price"] > prefs["max_budget"]:
            continue
        if prefs["max_distance_miles"] is not None and deal["distance_miles"] is not None and deal["distance_miles"] > prefs["max_distance_miles"]:
            continue
        if deal["fit"] is None:
            deal["fit"] = 1 if deal["business"].casefold() in favorites or cuisines and (deal["cuisine"] or "").casefold() in cuisines else 0
        deal.update(score_deal(deal, prefs["weights"]))
        if include_expired or not deal["expired"]:
            rows.append(deal)
    return sorted(rows, key=lambda d: (not d["verified_record"], -d["score"]))
