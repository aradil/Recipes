"""Estimate per-serving nutrition for the Taco Pâté Chinois.

Usage: python3 -I tools/nutrition-taco-pate-chinois.py path/to/tempolife-foods.json

Data: TempoLife food database (tempolife.app, CC-BY-4.0), npm/PyPI package
"tempo-food-db". Only rows with source == "usda_sr_legacy" are used (per 100 g).
"""
import json, sys

SERVINGS = 8
GARLIC_SALT_TSP = 1.0            # about 1 tsp in total, meat and mash
GARLIC_SALT_NA_PER_TSP = 1300    # mg, assumed typical label value; brands vary

rows = [r for r in json.load(open(sys.argv[1])) if r.get("source") == "usda_sr_legacy"]

def food(name, kcal=None):
    # Some foods are listed twice with the same values, so take the first match.
    hits = [r for r in rows if r["name"] == name and (kcal is None or r["kcal_per_100g"] == kcal)]
    assert hits, name
    assert len({(h["kcal_per_100g"], h["salt_g"]) for h in hits}) == 1, name
    return hits[0]

# Canadian "extra lean" ground pork is at most 10% fat. The database has 4% and
# 16% fat, so their average (10%) is used.
_a, _b = food("Pork, ground, 84% lean / 16% fat, raw"), food("Pork, ground, 96% lean / 4% fat, raw")
xlean = {k: ((_a[k] or 0) + (_b[k] or 0)) / 2 for k in _a if isinstance(_a[k], (int, float)) or isinstance(_b[k], (int, float))}

# (label, db entry, grams in the whole dish). Canned weights are drained estimates.
# Toppings are not counted.
items = [
    ("Ground pork, extra lean, raw", xlean, 900),
    ("Canola oil, 30 mL", food("Oil, canola"), 28),
    ("Cornstarch, 1 tbsp", food("Cornstarch"), 8),
    ("Potatoes, russet, peeled and trimmed", food("Potatoes, russet, flesh and skin, raw"), 1300),
    ("Kidney beans, 540 mL can, drained", food("Beans, kidney, red, mature seeds, canned", 121.0), 340),
    ("Diced tomatoes, 796 mL can, drained", next(r for r in rows if r["name"] == "Tomatoes, red, ripe, canned, packed in tomato juice" and r["salt_g"] > 0.2), 480),
    ("Corn, 2 x 341 mL cans, drained", food("Corn, sweet, yellow, canned, drained solids"), 480),
    ("Onion, 1 medium", food("Onions, raw"), 150),
    ("Garlic, 3 cloves", food("Garlic, raw"), 9),
    ("Cream cheese", food("Cheese, cream"), 125),
    ("Coffee cream (18-20%), 125 mL", food("Cream, fluid, light (coffee cream or table cream)"), 128),
    ("Old cheddar", food("Cheese, cheddar"), 200),
    ("Chili powder, 5 tsp", food("Spices, chili powder"), 13.5),
    ("Cumin, 1 1/4 tsp", food("Spices, cumin seed"), 2.6),
    ("Oregano, 1 1/4 tsp", food("Spices, oregano, dried"), 1.3),
]

keys = dict(kcal="kcal_per_100g", protein="protein_g", carbs="carbs_g", fat="fat_g",
            sat="saturated_fat_g", fibre="fiber_g", sugar="sugar_g")
tot = {k: 0.0 for k in keys}
sodium = GARLIC_SALT_TSP * GARLIC_SALT_NA_PER_TSP
for label, f, g in items:
    for k, col in keys.items():
        tot[k] += (f.get(col) or 0) * g / 100
    sodium += f["salt_g"] * g / 100 / 2.5 * 1000   # DB salt_g = sodium x 2.5
    print(f"{label:40s} {g:6.0f} g {f['kcal_per_100g'] * g / 100:6.0f} kcal")
print(f"\nPer serving (1/{SERVINGS}):")
for k, v in tot.items():
    print(f"  {k:8s} {v / SERVINGS:7.1f}")
print(f"  sodium   {sodium / SERVINGS:7.0f} mg")
