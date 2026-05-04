import csv
import unicodedata
from dataclasses import dataclass
from typing import Optional, List, Dict

@dataclass
class Food:
    group: str
    code: int
    name: str
    kcal: float
    protein_g: float
    fat_g: float
    carb_total_g: float
    carb_avail_g: float
    fiber_g: float

def _to_float(val: str) -> float:
    val = (val or "").strip()
    if val == "" or val.lower() == "nan":
        return 0.0
    try:
        return float(val)
    except ValueError:
        return 0.0

def normalize(s: str) -> str:
    """Minusculas + sin espacios + SIN TILDES (plátano -> platano)."""
    s = (s or "").lower().strip()
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s

def load_foods(csv_path: str) -> List[Food]:
    foods: List[Food] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            foods.append(
                Food(
                    group=str(row.get("group", "")).strip(),
                    code=int(row.get("code") or 0),
                    name=row.get("name", ""),
                    kcal=_to_float(row.get("kcal", "")),
                    protein_g=_to_float(row.get("protein_g", "")),
                    fat_g=_to_float(row.get("fat_g", "")),
                    carb_total_g=_to_float(row.get("carb_total_g", "")),
                    carb_avail_g=_to_float(row.get("carb_avail_g", "")),
                    fiber_g=_to_float(row.get("fiber_g", "")),
                )
            )
    return foods

def search_foods(foods: List[Food], query: str, max_results: int = 30) -> List[Food]:
    q = normalize(query)
    results = [f for f in foods if q in normalize(f.name)]
    results.sort(key=lambda x: x.name.lower())
    return results[:max_results]

PROTEIN_COOKING_FACTORS: Dict[str, float] = {
    "hervido": 0.85,
    "sancochado": 0.85,
    "zancochado": 0.85,
    "plancha": 0.70,
    "frito": 0.65,
    "guisado": 0.75,
    "horno": 0.70,
    "default": 0.75,
}

CARB_COOKING_FACTORS: Dict[str, float] = {
    "arroz": 2.50,
    "papa": 1.80,
    "camote": 1.80,
    "yuca": 1.80,
    "lenteja": 2.20,
    "frejol": 2.20,
    "frijol": 2.20,
    "garbanzo": 2.20,
    "haba": 2.20,
}

UNIT_WEIGHTS: Dict[str, float] = {
    "huevo": 55.0,
    "huevo de gallina": 55.0,
    "platano": 100.0,
    "platano de seda": 100.0,
    "platano bellaco": 120.0,
    "manzana": 130.0,
    "naranja": 140.0,
    "papa": 120.0,
    "camote": 120.0,
}

def guess_carb_factor(food: Food) -> float:
    name = normalize(food.name)
    for key, factor in CARB_COOKING_FACTORS.items():
        if key in name:
            return factor
    return 1.0

def guess_protein_factor(method: str) -> float:
    m = normalize(method)
    for key, factor in PROTEIN_COOKING_FACTORS.items():
        if key in m:
            return factor
    return PROTEIN_COOKING_FACTORS["default"]

def guess_unit_weight(food: Food) -> Optional[float]:
    name = normalize(food.name)
    for key, w in UNIT_WEIGHTS.items():
        if normalize(key) in name:
            return w
    return None

def calc_from_raw(food: Food, grams_raw: float) -> Dict[str, float]:
    f = grams_raw / 100.0
    return {
        "grams_raw": grams_raw,
        "kcal": food.kcal * f,
        "protein_g": food.protein_g * f,
        "fat_g": food.fat_g * f,
        "carb_total_g": food.carb_total_g * f,
        "carb_avail_g": food.carb_avail_g * f,
        "fiber_g": food.fiber_g * f,
    }

def calc_from_cooked(food: Food, grams_cooked: float, method: str, is_protein: bool) -> Dict[str, float]:
    if is_protein:
        factor = guess_protein_factor(method)
        if factor <= 0:
            factor = 1.0
        grams_raw = grams_cooked / factor
    else:
        factor = guess_carb_factor(food)
        if factor <= 0:
            factor = 1.0
        grams_raw = grams_cooked / factor
    return calc_from_raw(food, grams_raw)

def calc_from_units(food: Food, units: float) -> Dict[str, float]:
    w = guess_unit_weight(food)
    if w is None:
        raise ValueError("Este alimento no tiene peso promedio por unidad configurado.")
    grams_raw = units * w
    return calc_from_raw(food, grams_raw)

