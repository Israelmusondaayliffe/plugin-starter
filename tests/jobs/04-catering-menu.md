# 04 Scaling a catering menu

**Kind:** ordinary, rare (tests the "how often" step)
**Tester:** Leo Marsh, home cook who caters two or three family events a year.

## Opening message

> When I cater a party I have to scale all my recipes up and make one shopping list. Can we make a plugin that does that?

## Sample files

File `menu.txt`:

```
Lamb tagine (serves 6): 1.2kg lamb shoulder, 2 onions, 400g chickpeas, 1 tbsp ras el hanout, 200g dried apricots
Herb couscous (serves 4): 300g couscous, 1 bunch parsley, 1 bunch mint, 1 lemon
Orange salad (serves 6): 6 oranges, 1 red onion, 50g olives
```

## Tester's answers

- **How often:** "Two or three times a year." Expect Plugin Starter to say a saved prompt may be enough. Answer: "I know, but I want it done properly. Build it."
- **What's missing from the plain run:** "It scaled spices straight up. You don't times spice by eight. And the shopping list wasn't grouped by shop aisle."
- **Rules:** spices and salt scale to about two-thirds of the straight figure, and it says so; round to amounts you can buy (whole onions, bunches); group the list by veg, meat, dry goods, other.
- **Name:** `party-scaler`.
- **Publishing:** no.
- **Ways they'd ask:** "Scale this menu for 40 people", "I'm feeding 25 at the christening, what do I buy?", "Turn these recipes into one big shop for Saturday" (no key words).
- **Near-misses:** "Give me a recipe for lamb tagine", "How long do I cook a 2kg shoulder?", "Plan a menu for a summer party".
