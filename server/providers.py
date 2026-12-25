"""Провайдеры цен.

Официальных публичных API с ценами у Пятёрочки, Магнита, Ленты и ВкусВилла
для сторонних разработчиков нет. Поэтому используется слой провайдеров:

  * StaticCatalogProvider — встроенный каталог + локальные правки из data/prices.json,
    работает всегда, без интернета и ключей.
  * ExternalApiProvider — подключает любой реальный источник цен (партнёрский фид,
    агрегатор, собственный сервис/парсер) по URL и ключу из config.json или env.

Контракт провайдера: get_prices() -> {
    "source": "demo" | "api" | "demo+override",
    "updated_at": ISO-дата,
    "prices": {store_id: {product_id: цена_за_упаковку}},
    "warning": Optional[str],
}
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from catalog import BASE_PRICES, PRODUCTS_BY_ID, STORES_BY_ID

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OVERRIDES_FILE = DATA_DIR / "prices.json"
CONFIG_FILE = ROOT / "config.json"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class StaticCatalogProvider:
    """Базовые цены + пользовательские правки из data/prices.json."""

    name = "static"

    def get_prices(self) -> dict:
        prices = {sid: dict(p) for sid, p in BASE_PRICES.items()}
        overrides = self._load_overrides()
        for key, value in overrides.items():
            store_id, product_id = key.split(":", 1)
            if store_id in prices and product_id in prices[store_id]:
                prices[store_id][product_id] = float(value)
        return {
            "source": "api" if os.getenv("PRICE_API_URL") else ("override" if overrides else "demo"),
            "source_label": "Каталог приложения" if not overrides else "Каталог + ваши цены",
            "updated_at": _now_iso(),
            "prices": prices,
            "warning": None,
        }

    @staticmethod
    def load_overrides() -> dict:
        return StaticCatalogProvider._load_overrides()

    @staticmethod
    def _load_overrides() -> dict:
        if not OVERRIDES_FILE.exists():
            return {}
        try:
            data = json.loads(OVERRIDES_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (ValueError, OSError):
            return {}

    @staticmethod
    def save_override(store_id: str, product_id: str, price: float) -> None:
        if store_id not in STORES_BY_ID or product_id not in PRODUCTS_BY_ID:
            raise ValueError("Неизвестный магазин или продукт")
        if not isinstance(price, (int, float)) or price <= 0 or price > 100000:
            raise ValueError("Некорректная цена")
        overrides = StaticCatalogProvider._load_overrides()
        overrides[f"{store_id}:{product_id}"] = round(float(price), 2)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        OVERRIDES_FILE.write_text(
            json.dumps(overrides, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    @staticmethod
    def save_overrides_bulk(items: dict) -> int:
        """Пакетно сохраняет цены: {"magnit": {"potato": 69}} или {"magnit:potato": 69}."""
        if not isinstance(items, dict):
            raise ValueError("Ожидается объект с ценами")
        flat = {}
        for key, value in items.items():
            if isinstance(value, dict):
                store_id = str(key)
                if store_id not in STORES_BY_ID:
                    continue
                for pid, price in value.items():
                    flat[f"{store_id}:{pid}"] = price
            elif isinstance(key, str) and ":" in key:
                flat[key] = value
        valid = {}
        for key, price in flat.items():
            store_id, pid = key.split(":", 1)
            if store_id not in STORES_BY_ID or pid not in PRODUCTS_BY_ID:
                continue
            if not isinstance(price, (int, float)) or isinstance(price, bool) or not 0 < price < 100000:
                raise ValueError(f"Некорректная цена для {key}: {price}")
            valid[key] = round(float(price), 2)
        if not valid:
            raise ValueError("Не найдено ни одной подходящей цены")
        overrides = StaticCatalogProvider._load_overrides()
        overrides.update(valid)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        OVERRIDES_FILE.write_text(
            json.dumps(overrides, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return len(valid)

    @staticmethod
    def reset_overrides() -> None:
        if OVERRIDES_FILE.exists():
            OVERRIDES_FILE.unlink()


class ExternalApiProvider:
    """Подключение внешнего API цен.

    Ожидает JSON одного из двух видов:
      1) {"prices": {"pyaterochka": {"potato": 69, ...}, ...}, "updated_at": "..."}
      2) {"items": [{"store": "pyaterochka", "sku": "potato", "price": 69}, ...]}

    Дополнительно поддерживается config["sku_map"] для сопоставления артикулов
    внешнего источника с внутренними id продуктов.
    """

    name = "external_api"

    def __init__(self, config: dict):
        self.url = config["url"]
        self.api_key = config.get("api_key", "")
        self.timeout = float(config.get("timeout", 8))
        self.sku_map = config.get("sku_map", {})
        self.headers = {"Accept": "application/json"}
        if self.api_key:
            self.headers["X-API-Key"] = self.api_key
        if config.get("auth_header"):
            self.headers[config["auth_header"]] = self.api_key
        self.static = StaticCatalogProvider()

    def get_prices(self) -> dict:
        base = self.static.get_prices()
        try:
            request = urllib.request.Request(self.url, headers=self.headers, method="GET")
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            prices = self._parse(payload, base["prices"])
            return {
                "source": "api",
                "source_label": "Реальные цены (API)",
                "updated_at": payload.get("updated_at") or _now_iso(),
                "prices": prices,
                "warning": None,
            }
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, OSError) as exc:
            return {
                **base,
                "source": "demo",
                "source_label": "Каталог приложения (API недоступен)",
                "warning": f"Не удалось обновить цены из API: {exc}",
            }

    def _parse(self, payload: dict, fallback: dict) -> dict:
        prices = {sid: dict(p) for sid, p in fallback.items()}
        if isinstance(payload.get("prices"), dict):
            for store_id, items in payload["prices"].items():
                if store_id not in prices or not isinstance(items, dict):
                    continue
                for raw_sku, price in items.items():
                    pid = self._map_sku(raw_sku)
                    if pid in prices[store_id] and self._valid_price(price):
                        prices[store_id][pid] = float(price)
        elif isinstance(payload.get("items"), list):
            for item in payload["items"]:
                if not isinstance(item, dict):
                    continue
                store_id = item.get("store")
                pid = self._map_sku(item.get("sku") or item.get("product_id"))
                price = item.get("price")
                if store_id in prices and pid in prices[store_id] and self._valid_price(price):
                    prices[store_id][pid] = float(price)
        else:
            raise ValueError("Неизвестный формат ответа API")
        return prices

    def _map_sku(self, raw_sku):
        if raw_sku is None:
            return None
        raw = str(raw_sku)
        return self.sku_map.get(raw, raw)

    @staticmethod
    def _valid_price(value) -> bool:
        return isinstance(value, (int, float)) and not isinstance(value, bool) and 0 < value < 100000


def load_config() -> dict:
    config = {}
    if CONFIG_FILE.exists():
        try:
            config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except ValueError:
            config = {}
    if os.getenv("PRICE_API_URL"):
        config["price_api"] = {
            **config.get("price_api", {}),
            "url": os.environ["PRICE_API_URL"],
            "api_key": os.getenv("PRICE_API_KEY", config.get("price_api", {}).get("api_key", "")),
        }
    return config


def get_provider() -> StaticCatalogProvider | ExternalApiProvider:
    config = load_config()
    api = config.get("price_api")
    if isinstance(api, dict) and api.get("url"):
        return ExternalApiProvider(api)
    return StaticCatalogProvider()
