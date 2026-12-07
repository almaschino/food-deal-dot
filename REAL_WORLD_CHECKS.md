# Repeatable live-search checks

Observed 2026-12-06 from public first-party pages. Reopen every link when rerunning; offers and terms can change. These checks exercise the search skill's evidence rules. They are not automated tests of the ChatGPT host.

| Request | First-party source | Expected result from the evidence |
| --- | --- | --- |
| “Is Cassano's large Super Deluxe coupon valid at my store tonight?” | [Cassano's specials](https://www.cassanos.com/specials-promos/) | Official page advertises $3 off with code `SUPER`, but says participating locations only and gives no explicit end date. Label **officially advertised; local eligibility unclear** until a specific store and date are confirmed. |
| “Find Sunday 4 PM happy hour at the Woodbridge Applebee's.” | [Woodbridge location](https://restaurants.applebees.com/en-us/nj/woodbridge/251-woodbridge-center-drive-92014) | Page says 3–6 PM Monday through Friday. Do **not** offer this happy hour as available Sunday. Its separate late-night special starts at 9 PM. |
| “Can I stack a Chipotle reward with another coupon?” | [Chipotle Rewards terms](https://www.chipotle.com/rewards-terms) | Terms say rewards cannot be combined with other promotions unless that specific promotion permits it. Do **not** suggest stacking by default. |

To repeat: open the source, capture the date and exact location, compare time and eligibility, and record the evidence label. Do not infer checkout redemption or user membership from public pages.
