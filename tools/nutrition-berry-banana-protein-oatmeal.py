"""Estimate per-bowl nutrition for the Berry Banana Protein Oatmeal.

Usage: python3 -I tools/nutrition-berry-banana-protein-oatmeal.py path/to/tempolife-foods.json

Data: TempoLife food database (tempolife.app, CC-BY-4.0), npm/PyPI package
"tempo-food-db". Only rows with source == "usda_sr_legacy" are used (per 100 g).
The oats and protein powder use the product labels instead, as listed by retailers.
"""
import json, sys

rows = [r for r in json.load(open(sys.argv[1])) if r.get("source") == "usda_sr_legacy"]

def food(name, kcal):
    hits = [r for r in rows if r["name"] == name and r["kcal_per_100g"] == kcal]
    assert hits, name
    return hits[0]

def label(per, kcal, protein, carbs, fat, sat, fibre, sugar, sodium_mg):
    """Turn a product label (per `per` grams) into the same per-100 g format."""
    k = 100 / per
    return dict(kcal_per_100g=kcal * k, protein_g=protein * k, carbs_g=carbs * k, fat_g=fat * k,
                saturated_fat_g=sat * k, fiber_g=fibre * k, sugar_g=sugar * k,
                salt_g=sodium_mg * k * 2.5 / 1000)

# Quaker Quick Oats (Canada), per 40 g
OATS = label(40, 150, 5, 27, 3, 0.5, 4, 1, 0)
# Schinoussa Probiotic New Zealand Whey Isolate, French vanilla, per 30 g scoop
WHEY = label(30, 110, 25, 1, 0.3, 0.2, 0, 0, 35)

# (label, entry, grams in one bowl)
bowl = [
    ("Quick oats, dry, 250 mL", OATS, 80),
    ("Banana, 1 medium, peeled", food("Bananas, raw", 89.0), 118),
    ("Blueberries, frozen, 125 mL", food("Blueberries, frozen, unsweetened", 51.0), 75),
    ("Strawberries, frozen, 125 mL", food("Strawberries, frozen, unsweetened", 35.0), 75),
]
powder = [("Whey protein powder, 1 scoop", WHEY, 30)]
cream = [("Coffee cream (18%), 30 mL", food("Cream, fluid, light (coffee cream or table cream)", 195.0), 30)]

keys = dict(kcal="kcal_per_100g", protein="protein_g", carbs="carbs_g", fat="fat_g",
            sat="saturated_fat_g", fibre="fiber_g", sugar="sugar_g")

def report(title, items):
    print(f"\n{title}")
    for label, f, g in items:
        print(f"  {label:32s} {g:5.0f} g {f['kcal_per_100g'] * g / 100:5.0f} kcal")
    for k, col in keys.items():
        print(f"    {k:8s} {sum((f.get(col) or 0) * g / 100 for _, f, g in items):7.1f}")
    # DB salt_g = sodium x 2.5
    print(f"    sodium   {sum(f['salt_g'] * g / 100 / 2.5 * 1000 for _, f, g in items):7.0f} mg")

report("Bowl with protein powder", bowl + powder)
report("Bowl without protein powder", bowl)
report("Bowl with protein powder, plus a coffee with cream", bowl + powder + cream)
