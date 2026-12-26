"""Estimate per-chimichanga nutrition for the Air Fried Pulled Pork Chimichangas.

Usage: python3 -I tools/nutrition-chimichangas.py path/to/tempolife-foods.json

Data: TempoLife food database (tempolife.app, CC-BY-4.0), npm/PyPI package
"tempo-food-db". Only rows with source == "usda_sr_legacy" are used (per 100 g).
"""
import json, sys

SERVINGS = 8
COOKED_YIELD = 0.60                          # raw to shredded, drained pork
PORK_USED = 700                              # g, about 1.25 L / 5 cups shredded
PORK_SHARE = PORK_USED / (1500 * COOKED_YIELD)  # the rest is frozen
NA_FRACTION_OF_SALT = 0.3934

rows = [r for r in json.load(open(sys.argv[1])) if r.get("source") == "usda_sr_legacy"]

def food(name, kcal=None):
    hits = [r for r in rows if r["name"] == name and (kcal is None or r["kcal_per_100g"] == kcal)]
    assert len(hits) == 1, (name, len(hits))
    return hits[0]

# (label, db entry, grams eaten across all 8). Cooker liquid, onion and garlic
# are drained off (orange juice too); rice, jalapeno and leftover beans are not counted.
items = [
    ("Pork shoulder, cooked, drained", food("Pork, fresh, shoulder, (Boston butt), blade (steaks)", 267.0), PORK_USED),
    ("Chili powder", food("Spices, chili powder"), 8.5),
    ("Cumin", food("Spices, cumin seed"), 2.5),
    ("Flour, plus dusting", food("Wheat flour, white, all-purpose"), 515),
    ("Butter, unsalted", food("Butter, without salt"), 155),
    ("Vegetable oil, 75 mL", food("Oil, canola"), 68),
    ("Onions: filling, sauce, guac", food("Onions, raw"), 350),
    ("Garlic, 7 cloves", food("Garlic, raw"), 21),
    ("Green bell peppers, 3 medium", food("Peppers, sweet, green, raw"), 400),
    ("Worcestershire with pork, 1 tbsp (all counted)", food("Sauce, worcestershire"), 17),
    ("Cilantro", food("Coriander (cilantro) leaves, raw"), 14),
    ("Tomatoes, 3 small", food("Tomatoes, red, ripe, raw"), 273),
    ("Sour cream, 375 mL", food("Cream, sour, cultured"), 345),
    ("Refried beans, 240 mL", food("Refried beans, canned, traditional, reduced sodium"), 245),
    ("Monterey Jack, 625 mL", food("Cheese, monterey"), 283),
    ("Avocados, 4 x 136 g", food("Avocados, raw"), 544),
    ("Lime juice", food("Lime juice, raw"), 45),
    ("Lettuce, 1 small head", food("Lettuce, iceberg, raw"), 300),
    ("Sugar", food("Sugars, granulated"), 1),
]
table_salt = 4.5 + 0.7 + 5 * PORK_SHARE   # g NaCl: 3/4 tsp fine in tortillas, pinches in sauce, 1 tsp kosher in pork rub

keys = dict(kcal="kcal_per_100g", protein="protein_g", carbs="carbs_g", fat="fat_g",
            sat="saturated_fat_g", fibre="fiber_g", sugar="sugar_g")
tot = {k: 0.0 for k in keys}
sodium = table_salt * NA_FRACTION_OF_SALT * 1000
for label, f, g in items:
    for k, col in keys.items():
        tot[k] += (f[col] or 0) * g / 100
    sodium += f["salt_g"] * g / 100 / 2.5 * 1000   # DB salt_g = sodium x 2.5
    print(f"{label:46s} {g:6.1f} g {f['kcal_per_100g'] * g / 100:6.0f} kcal {f['salt_g'] * g / 2.5 * 10 / SERVINGS:5.0f} mg Na each")
print(f"\nPer chimichanga (1/{SERVINGS}):")
for k, v in tot.items():
    print(f"  {k:8s} {v / SERVINGS:7.1f}")
print(f"  (added salt {table_salt * NA_FRACTION_OF_SALT * 1000 / SERVINGS:.0f} mg Na each)")
print(f"  sodium   {sodium / SERVINGS:7.0f} mg")
