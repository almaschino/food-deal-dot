import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from food_deal import DEFAULT_WEIGHTS, add_deal, connect, get_preferences, list_deals, score_deal, set_business, set_preferences


class DealTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "deals.sqlite3"
        self.db = connect(self.path)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def deal(self, **changes):
        data = dict(business="Example Cafe", location="Main Street", title="Lunch special", category="restaurant", source_url="https://example.com/offer", status="verified", advertised_price=8, regular_price=10)
        data.update(changes)
        return data

    def test_records_and_preferences_survive_reopen(self):
        add_deal(self.db, self.deal())
        set_preferences(self.db, {"weights": {**DEFAULT_WEIGHTS, "savings": 50}})
        set_business(self.db, "Example Cafe", "favorite")
        self.db.close()
        self.db = connect(self.path)
        self.assertEqual(len(list_deals(self.db)), 1)
        self.assertEqual(get_preferences(self.db)["favorites"], ["Example Cafe"])
        self.assertEqual(get_preferences(self.db)["weights"]["savings"], 50)

    def test_expired_and_excluded_are_not_recommended(self):
        past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
        add_deal(self.db, self.deal(ends_at=past))
        self.assertEqual(list_deals(self.db), [])
        self.assertTrue(list_deals(self.db, include_expired=True)[0]["expired"])
        add_deal(self.db, self.deal(business="Excluded Place"))
        set_business(self.db, "excluded place", "excluded")
        self.assertEqual(list_deals(self.db), [])

    def test_score_does_not_turn_lead_into_verified(self):
        lead = self.deal(status="lead", fit=1, convenience=1, quality=1)
        scored = score_deal(lead, DEFAULT_WEIGHTS)
        self.assertFalse(scored["verified_record"])
        self.assertEqual(scored["factors"]["confidence"], .15)

    def test_bad_weights_and_bad_source_rejected(self):
        with self.assertRaises(ValueError):
            set_preferences(self.db, {"weights": {k: 0 for k in DEFAULT_WEIGHTS}})
        with self.assertRaises(ValueError):
            add_deal(self.db, self.deal(source_url="javascript:alert(1)"))

    def test_personal_filters_and_favorite_fit(self):
        add_deal(self.db, self.deal(business="Favorite Cafe", cuisine="Italian", distance_miles=3))
        add_deal(self.db, self.deal(business="Far Cafe", cuisine="Italian", distance_miles=20))
        set_business(self.db, "Favorite Cafe", "favorite")
        set_preferences(self.db, {"max_budget": 9, "max_distance_miles": 5, "cuisines": ["Italian"]})
        deals = list_deals(self.db)
        self.assertEqual([d["business"] for d in deals], ["Favorite Cafe"])
        self.assertEqual(deals[0]["factors"]["fit"], 1)


if __name__ == "__main__":
    unittest.main()
