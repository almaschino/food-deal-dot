# Food Deal Bot companion

This repository contains the search skill for the existing private Food Deal Bot plugin and a separate local deal dashboard. It contains no credentials or personal deal records.

## Run locally

Requires Python 3.10+. Run `python dashboard.py` and open http://127.0.0.1:8765. The dashboard saves records and preferences in a local SQLite file. It supports adjustable ranking weights, favorite and excluded businesses, cuisines, price limits, and distance limits. Run tests with `python -m unittest discover -s tests -v`.

## Current scope

The private ChatGPT plugin 0.2.0 covers expanded search categories, evidence checks, and a configurable scoring rubric. It can use preferences within a conversation. It does not read or write this local database. The local dashboard does not search the web automatically. Recheck every stored deal at its original source before relying on it. Automated searches and notifications are deferred.

The tests use fictitious businesses. `REAL_WORLD_CHECKS.md` records repeatable checks against public restaurant sources. Local database files and Python caches are excluded by `.gitignore`.
