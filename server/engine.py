"""Расчёт стоимости блюд и подбор меню под бюджет, гостей и магазин."""

from __future__ import annotations

import math
from collections import defaultdict

from catalog import PRODUCTS_BY_ID, RECIPES
from photos import PHOTOS

COURSE_LABELS = {"main": "Основное", "side": "Салат / закуска", "dessert": "Десерт"}


def format_amount(amount: float, unit: str) -> str:
    if unit == "шт":
        value = f"{amount:g}".replace(".", ",")
        return f"{value} шт"
    rounded = int(round(amount))
    return f"{rounded} {unit}"


def calc_line(product_id: str, amount: float, price: float) -> dict:
    """Сколько упаковок нужно купить под нужное количество продукта."""
    product = PRODUCTS_BY_ID[product_id]
    pack_size = product["pack_size"]
    packs = max(1, math.ceil((amount - 1e-9) / pack_size))
    return {
        "product_id": product_id,
        "name": product["name"],
        "emoji": product["emoji"],
        "unit": product["unit"],
        "amount": round(amount, 2),
        "amount_label": format_amount(amount, product["unit"]),
        "packs": packs,
        "pack_size": pack_size,
        "pack_price": round(price, 2),
        "cost": round(packs * price, 2),
        "pantry": bool(product.get("pantry", False)),
        "category": product["category"],
    }


def aggregate_lines(ingredient_groups: list[list[dict]], prices: dict, include_pantry: bool) -> list[dict]:
    """Суммирует одинаковые продукты по нескольким блюдам и считает упаковки."""
    totals = defaultdict(float)
    for group in ingredient_groups:
        for ing in group:
            totals[ing["id"]] += ing["amount"]
    lines = []
    for pid, amount in totals.items():
        line = calc_line(pid, amount, prices[pid])
        if line["pantry"] and not include_pantry:
            continue
        lines.append(line)
    lines.sort(key=lambda line: (-line["cost"], line["name"]))
    return lines


def total_of(lines: list[dict]) -> float:
    return round(sum(line["cost"] for line in lines), 2)


def compute_recipe(recipe: dict, guests: int, prices: dict, include_pantry: bool) -> dict:
    scale = guests / recipe["base_servings"]
    scaled = [{"id": ing["id"], "amount": ing["amount"] * scale} for ing in recipe["ingredients"]]
    lines = aggregate_lines([scaled], prices, include_pantry)
    pantry_lines = [calc_line(ing["id"], ing["amount"] * scale, prices[ing["id"]])
                    for ing in recipe["ingredients"]]
    pantry_cost = total_of([line for line in pantry_lines if line["pantry"]])
    cost = total_of(lines)
    return {
        "id": recipe["id"],
        "title": recipe["title"],
        "emoji": recipe["emoji"],
        "category": recipe["category"],
        "course": recipe["course"],
        "minutes": recipe["minutes"],
        "difficulty": recipe["difficulty"],
        "rating": recipe["rating"],
        "tags": recipe["tags"],
        "description": recipe["description"],
        "steps": recipe["steps"],
        "photo": PHOTOS.get(recipe["id"]),
        "base_servings": recipe["base_servings"],
        "is_holiday": "новогоднее" in recipe["tags"],
        "cost": cost,
        "pantry_cost": pantry_cost,
        "per_guest": round(cost / guests, 2),
        "fits": cost <= 0,  # заполняется в recommend()
        "lines": lines,
    }


def _apply_filters(recipe: dict, filters: dict) -> bool:
    category = filters.get("category")
    if category and category != "all" and recipe["category"] != category:
        return False
    if filters.get("vegetarian") and "вегетарианское" not in recipe["tags"]:
        return False
    if filters.get("fast") and recipe["minutes"] > 20:
        return False
    if filters.get("kid") and "детское" not in recipe["tags"]:
        return False
    if filters.get("holiday") and "новогоднее" not in recipe["tags"]:
        return False
    if filters.get("salad_mayo") and recipe["category"] == "салат" and "майонез" not in recipe["tags"]:
        return False
    if filters.get("salad_nomayo") and recipe["category"] == "салат" and "без-майонеза" not in recipe["tags"]:
        return False
    return True


def _score_recipe(recipe: dict, budget: int) -> float:
    usage = min(recipe["cost"] / max(budget, 1), 1.0)
    if "новогоднее" in recipe["tags"]:
        # На праздничном столе салаты и закуски важнее горячего и десерта.
        course_bonus = {"main": 2, "side": 10, "dessert": 3}.get(recipe["course"], 0)
    else:
        course_bonus = {"main": 6, "side": 2, "dessert": 0}.get(recipe["course"], 0)
    # Вкус + рациональное использование бюджета + скорость + приоритет блюдам нужного типа.
    return recipe["rating"] * 25 + (1 - abs(usage - 0.72)) * 18 - recipe["minutes"] / 12 + course_bonus


def recommend(
    guests: int,
    store_id: str,
    budget: int,
    prices: dict,
    include_pantry: bool = False,
    filters: dict | None = None,
) -> dict:
    filters = filters or {}
    guests = max(1, min(30, int(guests)))
    budget = max(50, min(100000, int(budget)))
    store_prices = prices[store_id]

    computed = [
        compute_recipe(recipe, guests, store_prices, include_pantry)
        for recipe in RECIPES
        if _apply_filters(recipe, filters)
    ]
    for item in computed:
        item["fits"] = item["cost"] <= budget

    fitting = sorted(
        [item for item in computed if item["fits"]],
        key=lambda item: _score_recipe(item, budget),
        reverse=True,
    )
    over = sorted([item for item in computed if not item["fits"]], key=lambda item: item["cost"])

    holiday = bool(filters.get("holiday"))
    menus = (
        build_holiday_menus(computed, guests, budget, include_pantry, store_prices)
        if holiday
        else build_menus(computed, guests, budget, include_pantry, store_prices)
    )
    cheapest = min(computed, key=lambda item: item["cost"]) if computed else None

    return {
        "guests": guests,
        "store_id": store_id,
        "budget": budget,
        "include_pantry": include_pantry,
        "filters": filters,
        "holiday": holiday,
        "affordable_count": len(fitting),
        "total_count": len(computed),
        "cheapest": cheapest,
        "recipes": fitting + over,
        "menus": menus,
        "holiday_extras": holiday_extras(store_prices) if holiday else [],
    }


def build_menus(computed: list[dict], guests: int, budget: int, include_pantry: bool, store_prices: dict) -> list[dict]:
    """Собирает меню из 2–3 блюд с общей закупкой (общие продукты не платятся дважды)."""
    # В меню собираем обед/ужин: основное (или суп) + салат + десерт.
    mains = [i for i in computed if i["category"] in ("основное", "суп") and i["cost"] <= budget]
    sides = [i for i in computed if i["category"] == "салат" and i["cost"] <= budget]
    desserts = [i for i in computed if i["category"] == "десерт" and i["cost"] <= budget]

    mains = sorted(mains, key=lambda i: _score_recipe(i, budget), reverse=True)[:14]
    sides = sorted(sides, key=lambda i: i["cost"])[:8]
    desserts = sorted(desserts, key=lambda i: i["cost"])[:6]

    combos = []
    for main in mains:
        for side in sides:
            combos.append([main, side])
            for dessert in desserts:
                combos.append([main, side, dessert])
        # Если салаты отфильтрованы, показываем соло-основу как «меню» не будем,
        # но десерт к основному допустим.
        for dessert in desserts:
            combos.append([main, dessert])

    scaled_map = scale_ingredients(guests)

    results = []
    seen = set()
    for combo in combos:
        key = tuple(sorted(item["id"] for item in combo))
        if key in seen:
            continue
        seen.add(key)
        groups = [scaled_map[item["id"]] for item in combo]
        lines = aggregate_lines(groups, store_prices, include_pantry)
        cost = total_of(lines)
        if cost > budget:
            continue
        separate = sum(item["cost"] for item in combo)
        savings = round(separate - cost, 2)
        avg_rating = sum(item["rating"] for item in combo) / len(combo)
        score = avg_rating * 25 + len(combo) * 8 + savings / 25 - abs(cost / budget - 0.85) * 20
        results.append({
            "id": "+".join(item["id"] for item in combo),
            "items": [{"id": item["id"], "title": item["title"], "emoji": item["emoji"],
                       "category": item["category"], "minutes": item["minutes"],
                       "photo": PHOTOS.get(item["id"])} for item in combo],
            "cost": cost,
            "per_guest": round(cost / guests, 2),
            "left": round(budget - cost, 2),
            "savings": savings,
            "total_minutes": max(item["minutes"] for item in combo) + 10 * (len(combo) - 1),
            "score": round(score, 2),
            "lines": lines,
        })

    results.sort(key=lambda menu: menu["score"], reverse=True)
    # Ограничиваем до 8 и стараемся показать разные основные блюда.
    picked = []
    used_mains = set()
    for menu in results:
        main = menu["items"][0]["id"]
        if main in used_mains and len(results) > len(picked):
            continue
        picked.append(menu)
        used_mains.add(main)
        if len(picked) >= 8:
            break
    for menu in results:
        if len(picked) >= 8:
            break
        if menu not in picked:
            picked.append(menu)
    return picked


def scale_ingredients(guests: int) -> dict:
    """Ингредиенты каждого рецепта, масштабированные под guests порций."""
    result = {}
    for recipe in RECIPES:
        scale = guests / recipe["base_servings"]
        result[recipe["id"]] = [{"id": ing["id"], "amount": ing["amount"] * scale}
                                for ing in recipe["ingredients"]]
    return result


def holiday_extras(prices: dict) -> list[dict]:
    """Традиционные мелочи для новогоднего стола, не входящие в рецепты."""
    items = [
        {"product_id": "tangerine", "title": "Мандарины", "emoji": "🍊", "amount": 1, "unit": "кг"},
        {"product_id": "sparkling", "title": "Игристое вино", "emoji": "🥂", "amount": 1, "unit": "бутылка"},
    ]
    out = []
    for item in items:
        product = PRODUCTS_BY_ID[item["product_id"]]
        out.append({**item, "cost": round(prices[item["product_id"]], 2)})
    return out


def build_holiday_menus(computed: list[dict], guests: int, budget: int, include_pantry: bool, store_prices: dict) -> list[dict]:
    """Праздничный стол: салат с майонезом + салат без майонеза + 1–2 закуски + горячее + десерт.

    Салатов и закусок в меню больше, чем горячих/пасных блюд; оба типа салатов
    обязательно присутствуют, если не отфильтрованы пользователем.
    """
    def pick(pred, limit, sort_key):
        items = [i for i in computed
                 if pred(i) and i["course"] != "drink" and i["cost"] <= budget]
        return sorted(items, key=sort_key)[:limit]

    mains = pick(lambda i: i["category"] == "основное", 4, lambda i: -_score_recipe(i, budget))
    mayo_pool = pick(lambda i: i["category"] == "салат" and "майонез" in i["tags"], 4, lambda i: -i["rating"])
    fresh_pool = pick(lambda i: i["category"] == "салат" and "без-майонеза" in i["tags"], 4, lambda i: -i["rating"])
    # Обычно на столе два разных салата: с майонезом и без. Если включён только один
    # из типов, берём два разных салата из доступных (или один, если он единственный).
    salad_pairs = []
    if mayo_pool and fresh_pool:
        salad_pairs = [[ms, fs] for ms in mayo_pool for fs in fresh_pool]
    else:
        pool = mayo_pool or fresh_pool
        salad_pairs = [[a, b] for i, a in enumerate(pool) for b in pool[i + 1:]] or [[a] for a in pool]
    snacks = pick(lambda i: i["category"] == "закуска", 5, lambda i: -i["rating"])
    desserts = pick(lambda i: i["category"] == "десерт", 3, lambda i: -i["rating"])
    drinks = [i for i in computed if i["course"] == "drink" and i["cost"] <= budget][:1]
    scaled_map = scale_ingredients(guests)

    combos = []
    for salads in salad_pairs:
        for snack in snacks:
            for dessert in desserts:
                base = salads + [snack, dessert]
                combos.append(base)
                for main in mains:
                    combos.append(base + [main])
                    for drink in drinks:
                        combos.append(base + [main, drink])
                for snack2 in snacks:
                    if snack2["id"] != snack["id"]:
                        combos.append(base + [snack2])

    results = []
    seen = set()
    for combo in combos:
        key = tuple(sorted(item["id"] for item in combo))
        if key in seen:
            continue
        seen.add(key)
        lines = aggregate_lines([scaled_map[item["id"]] for item in combo], store_prices, include_pantry)
        cost = total_of(lines)
        if cost > budget:
            continue
        separate = sum(item["cost"] for item in combo)
        savings = round(separate - cost, 2)
        avg_rating = sum(item["rating"] for item in combo) / len(combo)
        salad_snack_count = sum(1 for item in combo if item["category"] in ("салат", "закуска"))
        score = (avg_rating * 30 + salad_snack_count * 8 + len(combo) * 5
                 + savings / 20 - abs(cost / max(budget, 1) - 0.9) * 18)
        results.append({
            "id": "+".join(item["id"] for item in combo),
            "holiday": True,
            "items": [{"id": item["id"], "title": item["title"], "emoji": item["emoji"],
                       "category": item["category"], "minutes": item["minutes"],
                       "photo": PHOTOS.get(item["id"])} for item in combo],
            "cost": cost,
            "per_guest": round(cost / guests, 2),
            "left": round(budget - cost, 2),
            "savings": savings,
            "total_minutes": max(item["minutes"] for item in combo) + 10 * (len(combo) - 1),
            "score": round(score, 2),
            "lines": lines,
        })

    results.sort(key=lambda menu: menu["score"], reverse=True)
    picked, seen_signature = [], set()
    for menu in results:
        core = tuple(sorted(item["id"] for item in menu["items"] if item["category"] in ("салат", "закуска")))
        if core in seen_signature:
            continue
        picked.append(menu)
        seen_signature.add(core)
        if len(picked) >= 8:
            break
    for menu in results:
        if len(picked) >= 8:
            break
        if menu not in picked:
            picked.append(menu)
    return picked


def compare_stores(guests: int, budget: int, all_prices: dict, include_pantry: bool, filters: dict) -> list[dict]:
    """Сравнивает магазины: сколько блюд укладывается и сколько стоит самый дешёвый ужин."""
    result = []
    for store_id, prices in all_prices.items():
        computed = [
            compute_recipe(recipe, guests, prices, include_pantry)
            for recipe in RECIPES
            if _apply_filters(recipe, filters)
        ]
        fitting = [item for item in computed if item["cost"] <= budget]
        mains = [item for item in computed if item["course"] == "main"]
        result.append({
            "store_id": store_id,
            "affordable_count": len(fitting),
            "cheapest_main": min(mains, key=lambda i: i["cost"])["cost"] if mains else 0,
            "avg_main": round(sum(i["cost"] for i in mains) / len(mains)) if mains else 0,
        })
    return result
