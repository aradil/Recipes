"""Estimate per-serving nutrition for the Bacon & Beer Beef Stew.

Usage: python3 -I tools/nutrition.py path/to/tempolife-foods.json

Data: TempoLife food database (tempolife.app, CC-BY-4.0), npm/PyPI package
"tempo-food-db". Rows with source == "usda_sr_legacy" are USDA FoodData
Central SR Legacy values per 100 g.
"""
import json, sys

SERVINGS = 12
ALCOHOL_LOSS = 0.90      # share of beer alcohol assumed cooked off in a ~3.5 h braise
BEER_ABV = 0.045
NA_FRACTION_OF_SALT = 0.3934   # sodium share of table salt (NaCl)

rows = json.load(open(sys.argv[1]))
usda = [r for r in rows if r.get("source") == "usda_sr_legacy"]

def pick(name, exact=True):
    hits = [r for r in usda if (r["name"] == name if exact else name.lower() in r["name"].lower())]
    assert hits, name
    return hits

def avg(hits):
    keys = ["kcal_per_100g", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g", "saturated_fat_g", "salt_g"]
    out = {}
    for k in keys:
        vals = [h[k] for h in hits if h[k] is not None]
        out[k] = sum(vals) / len(vals) if vals else 0.0
    return out

def food(name, exact=True):
    return avg(pick(name, exact))

# (label, db entry, grams used in the whole pot)
items = [
    ("Bacon, 8 slices x 20 g raw",          food("Pork, cured, bacon, unprepared"),                160),
    ("Beef chuck for stew, raw",            food("Beef, chuck for stew, raw"),                    1800),
    ("All-purpose flour, 90 mL",            food("Wheat flour, white, all-purpose"),                47),
    ("Onions, 2 large x 150 g",             food("Onions, raw"),                                   300),
    ("Beer, 500 mL (alcohol mostly gone)",  food("Alcoholic beverage, beer, all"),                 500),
    ("Worcestershire, 4 tbsp",              food("Sauce, worcestershire"),                          68),
    ("Soy sauce (shoyu), 2 tbsp",           food("Soy sauce made from soy and wheat (shoyu)"),      32),
    ("Mustard (yellow stand-in for Dijon)", food("Mustard, prepared, yellow"),                      30),
    ("Garlic, 6 cloves x 3 g",              food("Garlic, raw"),                                    18),
    ("Thyme, dried, 2 tsp",                 food("Spices, thyme, dried"),                            2),
    ("Potatoes, 10 x 150 g",                food("Potatoes, flesh and skin, raw"),                1500),
    ("Carrots, 6 x 65 g",                   food("Carrots, raw"),                                  390),
    ("Red wine vinegar, 2 tbsp",            food("Vinegar, red wine"),                              30),
    ("Parsley, 4 tbsp chopped",             food("Parsley, fresh"),                                 15),
]
# Table salt is not in the dataset: pure NaCl, 2 tsp = 12 g.
salt = dict(kcal_per_100g=0, protein_g=0, carbs_g=0, fat_g=0, fiber_g=0, sugar_g=0, saturated_fat_g=0, salt_g=0)
items.append(("Table salt, 2 tsp", salt, 12))

# Beer: remove most of the alcohol's calories (7 kcal/g, 0.789 g/mL).
alc_kcal_per_100g = BEER_ABV * 0.789 * 7 * 100
for i, (label, f, g) in enumerate(items):
    if label.startswith("Beer"):
        f = dict(f); f["kcal_per_100g"] -= ALCOHOL_LOSS * alc_kcal_per_100g
        items[i] = (label, f, g)

tot = dict(kcal=0, protein=0, carbs=0, fat=0, fiber=0, sugar=0, sat=0, sodium_mg=0)
print(f"{'ingredient':40s} {'g':>6s} {'kcal':>6s}")
for label, f, g in items:
    k = g / 100
    tot["kcal"] += f["kcal_per_100g"] * k
    tot["protein"] += f["protein_g"] * k
    tot["carbs"] += f["carbs_g"] * k
    tot["fat"] += f["fat_g"] * k
    tot["fiber"] += f["fiber_g"] * k
    tot["sugar"] += f["sugar_g"] * k
    tot["sat"] += f["saturated_fat_g"] * k
    # DB "salt_g" uses the sodium x 2.5 convention; table salt is NaCl.
    if label.startswith("Table salt"):
        tot["sodium_mg"] += g * NA_FRACTION_OF_SALT * 1000
    else:
        tot["sodium_mg"] += f["salt_g"] * k / 2.5 * 1000
    print(f"{label:40s} {g:6.0f} {f['kcal_per_100g'] * k:6.0f}")

print("\nWhole pot:", {k: round(v) for k, v in tot.items()})
per = {k: v / SERVINGS for k, v in tot.items()}
print(f"\nPer serving (1/{SERVINGS}):")
for k, v in per.items():
    print(f"  {k:10s} {v:8.1f}")
