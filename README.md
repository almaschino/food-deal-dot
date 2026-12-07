# Food Deal Bot companion

An on-demand local deal journal and dashboard for the existing private Food Deal Bot ChatGPT plugin. This repository contains only generic source and tests. It has no plugin credentials or personal deal data. The plugin's current search instructions are included at `plugin/skills/food-deal-search/SKILL.md` for review.

The plugin searches for published deals on **any food item or cuisine**, including food happy hours, daily specials, and grocery promotions. It has no default health bias. It recommends a place only for its specific applicable food deal, and excludes signup, loyalty, first-order, and alcohol-only offers. Full-price restaurant suggestions are outside its scope.

## Run

Requires Python 3.10 or newer. From this directory:

```sh
python3 dashboard.py
```

Open <http://127.0.0.1:8765>. The SQLite database is created as `food-deals.sqlite3` in the current directory. Pass an alternate database path as the first argument. The dashboard binds to your own machine only.

Add an offer with its original source, location, terms, and evidence status. Save ranking weights, preferred cuisines, price and distance limits, and favorite or excluded businesses. Records and preferences persist in SQLite across restarts. The dashboard ranks nonexpired records; it displays expired records on request. A saved offer must be checked against its original source before relying on it. Entering “verified” is a manual claim by the person recording it, not an automated checkout test.

## Scope

The ChatGPT plugin remains a separate, instruction based search plugin. It does not currently read or write this SQLite database, and this dashboard does not perform live deal discovery. Live search must still verify prices, terms, dates, and location against first-party sources. There are no scheduled searches or notifications.

| Capability | Status |
| --- | --- |
| Any-food coverage, published food specials, no-signup and deal-only recommendations, evidence checks, and adjustable ranking rubric | Published in private plugin 0.2.2 |
| Other conversation-level preferences | Published in private plugin 0.2.2; no cross-chat saving |
| SQLite deal records, saved preferences, favorites, exclusions, and interactive dashboard | Working in this local companion; not connected to plugin |
| Automatic searches or notifications | Deferred |

Ranking weights default to savings 30, source confidence 25, personal fit 20, convenience 15, quality 10. They are normalized to 100, so any nonnegative proportions can be entered. Missing factor data scores zero. Score never upgrades an unverified lead to a verified offer. This is a comparative aid, not proof of deal validity.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

The tests cover SQLite persistence, weight storage, exclusions, expiration, evidence status, and input validation. They use fictitious businesses and do not make network calls.

`SEARCH_REGRESSION_CHECKS.md` lists prompts for manually checking the plugin's search behavior. These are not automated host tests.

## Privacy

The application listens on `127.0.0.1` and writes to a local SQLite file. Do not commit that file. The repository ignores local databases and Python caches. No credentials are needed.
