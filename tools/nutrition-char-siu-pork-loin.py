"""Estimate per-serving nutrition for the Char Siu-Style Pork Loin.

Usage: python3 -I tools/nutrition-char-siu-pork-loin.py path/to/tempolife-foods.json

Data: TempoLife food database (tempolife.app, CC-BY-4.0), npm/PyPI package
"tempo-food-db". Only rows with source == "usda_sr_legacy" are used (per 100 g).
"""
import json, sys

SERVINGS = 4
BONE = 0.20               # assumed share of the 1.5 kg roast that is bone
GLAZE = 60 / 195          # 60 mL of about 195 mL marinade is kept for the glaze
ABSORBED = 0.25           # assumed share of the rest that stays on the pork
EATEN = GLAZE + (1 - GLAZE) * ABSORBED

rows = [r for r in json.load(open(sys.argv[1])) if r.get("source") == "usda_sr_legacy"]

def food(name, kcal):
    hits = [r for r in rows if r["name"] == name and r["kcal_per_100g"] == kcal]
    assert hits, name
    return hits[0]

# (label, db entry, grams eaten from the whole recipe)
items = [
    ("Pork loin, lean and fat, raw, no bone", food("Pork, fresh, loin, whole, raw", 198.0), 1500 * (1 - BONE)),
    ("Hoisin, 60 mL", food("Sauce, hoisin, ready-to-serve", 220.0), 64 * EATEN),
    ("Honey, 60 mL (marinade)", food("Honey", 304.0), 84 * EATEN),
    ("Soy sauce, 45 mL", food("Soy sauce made from soy and wheat (shoyu)", 53.0), 48 * EATEN),
    ("Worcestershire, 15 mL", food("Sauce, worcestershire", 77.0), 17 * EATEN),
    ("Garlic, 4 cloves", food("Garlic, raw", 149.0), 12 * EATEN),
    ("Honey, 15 mL (glaze)", food("Honey", 304.0), 21),
    ("Table syrup, 30 mL", food("Syrups, table blends, pancake", 234.0), 40),
    ("Jasmine rice, 375 mL, dry", food("Rice, white, long-grain, raw", 365.0), 278),
    ("Broccoli, frozen", food("Broccoli, frozen, chopped, unprepared", 26.0), 500),
    ("Cucumber, 1", food("Cucumber, with peel, raw", 15.0), 300),
]

keys = dict(kcal="kcal_per_100g", protein="protein_g", carbs="carbs_g", fat="fat_g",
            sat="saturated_fat_g", fibre="fiber_g", sugar="sugar_g")
tot = {k: 0.0 for k in keys}
sodium = 0.0
for label, f, g in items:
    for k, col in keys.items():
        tot[k] += (f.get(col) or 0) * g / 100
    sodium += f["salt_g"] * g / 100 / 2.5 * 1000   # DB salt_g = sodium x 2.5
    print(f"{label:40s} {g:6.0f} g {f['kcal_per_100g'] * g / 100:6.0f} kcal")
print(f"\nPer serving (1/{SERVINGS}):")
for k, v in tot.items():
    print(f"  {k:8s} {v / SERVINGS:7.1f}")
print(f"  sodium   {sodium / SERVINGS:7.0f} mg")
