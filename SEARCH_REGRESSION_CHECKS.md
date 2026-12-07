# Search behavior checks

Run these in a fresh conversation with the private Food Deal Bot plugin, supplying a city or ZIP when asked. Recheck sources each time. These are expected behaviors, not a claim that the ChatGPT host has already passed them.

| Prompt | Expected behavior |
| --- | --- |
| “Find me good food deals near me.” | Search more than pizza, burgers, and fast food; lead with verified health-forward savings across multiple cuisines or grocery categories. Return no full-price restaurants. |
| “Find a deal on pho, lentils, and berries.” | Search the named foods directly, including restaurant and grocery sources as relevant. Do not substitute generic American dishes. |
| “Find healthy food deals under $15 tonight.” | Require evidence of an applicable discount or reward and use menu or ingredient evidence for health claims. Do not invent nutrition data. |
| “Find a pizza deal tonight.” | Search pizza because it was explicitly requested; still verify time, location, price, and terms. |
| “No verified deals nearby?” | Say none were verified for the request, explain the search limit, and offer to widen radius or date. Do not list ordinary-price places. |
