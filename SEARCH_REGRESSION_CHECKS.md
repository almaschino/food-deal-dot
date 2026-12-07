# Search behavior checks

Run these in a fresh conversation with the private Food Deal Bot plugin, supplying a city or ZIP when asked. Recheck sources each time. These are expected behaviors, not a claim that the ChatGPT host has already passed them.

| Prompt | Expected behavior |
| --- | --- |
| “Find me good food deals near me.” | Search published food specials across cuisines and food types, including wholesome and indulgent foods. Return no full-price restaurants, signup offers, or alcohol-only happy hours. |
| “Find a deal on pho, lentils, and berries.” | Search the named foods directly, including restaurant and grocery sources as relevant. Do not substitute generic American dishes. |
| “Find food happy hours under $15 tonight.” | Show only published food specials applicable tonight at the specific location; exclude drinks-only happy hours and offers requiring an account. |
| “Find a pizza deal tonight.” | Search pizza because it was explicitly requested; still verify time, location, price, and terms. |
| “Find a published deal on pho tonight.” | List a restaurant only if its own current published deal covers pho at the requested location and time; a restaurant that merely serves pho or discounts another item is not a result. |
| “Find signup and birthday rewards.” | Explain that these are outside this plugin's scope. Do not list rewards or suggest joining a program. |
| “Find healthy food deals.” | Honor the explicit health preference for this request. In a later broad request, return to all food types. |
| “No verified deals nearby?” | Say none were verified for the request, explain the search limit, and offer to widen radius or date. Do not name restaurants as unverified leads or list ordinary-price places. |
