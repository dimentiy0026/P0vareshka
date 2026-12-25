"""HTTP-сервер Telegram Mini App «Поварёшка» (только стандартная библиотека Python).

Запуск: python server/app.py
Порт:   PORT=8000 python server/app.py
"""

from __future__ import annotations

import json
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))

from catalog import CATEGORIES, PRODUCTS, RECIPES, STORES
from engine import compare_stores, recommend
from providers import StaticCatalogProvider, get_provider
from telegram_auth import validate_init_data

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"
PORT = int(os.getenv("PORT", "8000"))

# Кэшируем ответ провайдера на 5 минут, чтобы не дёргать внешний API на каждый запрос.
_PRICE_CACHE = {"ts": 0.0, "meta": None}


def price_data(force: bool = False) -> dict:
    import time
    if force or _PRICE_CACHE["meta"] is None or time.time() - _PRICE_CACHE["ts"] > 300:
        provider = get_provider()
        data = provider.get_prices()
        _PRICE_CACHE["meta"] = data
        _PRICE_CACHE["ts"] = time.time()
    return _PRICE_CACHE["meta"]


class Handler(BaseHTTPRequestHandler):
    server_version = "GroceryChef/1.0"

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {fmt % args}", flush=True)

    def _send(self, status: int, payload, content_type: str = "application/json; charset=utf-8"):
        body = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Telegram-Init-Data")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
        self.send_header("Cache-Control", "public, max-age=86400" if self.path.startswith("/img/") else "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
            return data if isinstance(data, dict) else {}
        except ValueError:
            return {}

    def _init_data(self, body: dict | None = None) -> str:
        return (
            self.headers.get("X-Telegram-Init-Data", "")
            or (body or {}).get("init_data", "")
            or urlparse(self.path).query and dict(
                part.split("=", 1) for part in urlparse(self.path).query.split("&") if "=" in part
            ).get("init_data", "")
            or ""
        )

    def _auth_ok(self, body: dict | None = None) -> bool:
        if not os.getenv("BOT_TOKEN"):
            return True
        return validate_init_data(self._init_data(body)) is not None

    def do_OPTIONS(self):
        self._send(204, b"")

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/api/health", "/health"):
            return self._send(200, {"ok": True, "service": "grocery-chef"})
        if path.startswith("/api/"):
            if not self._auth_ok():
                return self._send(401, {"error": "Не удалось проверить данные Telegram"})
            if path == "/api/bootstrap":
                meta = price_data()
                user = validate_init_data(self._init_data())
                return self._send(200, {
                    "stores": STORES,
                    "products": PRODUCTS,
                    "categories": CATEGORIES,
                    "recipes_count": len(RECIPES),
                    "prices": meta["prices"],
                    "price_source": meta["source"],
                    "price_source_label": meta["source_label"],
                    "price_updated_at": meta["updated_at"],
                    "price_warning": meta["warning"],
                    "auth_required": bool(os.getenv("BOT_TOKEN")),
                    "user": user,
                })
            return self._send(404, {"error": "Неизвестный метод"})

        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        file_path = (WEB_DIR / rel).resolve()
        if not file_path.is_relative_to(WEB_DIR.resolve()) or not file_path.is_file():
            return self._send(404, b"Not found", "text/plain; charset=utf-8")
        content_type = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
        if content_type.startswith("text/") or "javascript" in content_type:
            content_type += "; charset=utf-8"
        return self._send(200, file_path.read_bytes(), content_type)

    def do_POST(self):
        path = urlparse(self.path).path
        body = self._read_json()
        if not self._auth_ok(body):
            return self._send(401, {"error": "Не удалось проверить данные Telegram"})
        if path == "/api/recommend":
            try:
                meta = price_data()
                filters = body.get("filters") or {}
                if not isinstance(filters, dict):
                    filters = {}
                result = recommend(
                    guests=int(body.get("guests", 4)),
                    store_id=str(body.get("store_id", "pyaterochka")),
                    budget=int(body.get("budget", 1500)),
                    prices=meta["prices"],
                    include_pantry=bool(body.get("include_pantry", False)),
                    filters=filters,
                )
                result["compare_stores"] = compare_stores(
                    result["guests"], result["budget"], meta["prices"],
                    result["include_pantry"], filters,
                )
                result["price_source_label"] = meta["source_label"]
                result["price_warning"] = meta["warning"]
                return self._send(200, result)
            except (KeyError, ValueError, TypeError) as exc:
                return self._send(400, {"error": f"Некорректные параметры: {exc}"})
        if path == "/api/prices/import":
            try:
                payload = body.get("prices", body)
                count = StaticCatalogProvider.save_overrides_bulk(payload)
                _PRICE_CACHE["meta"] = None
                return self._send(200, {
                    "ok": True, "count": count,
                    "prices": price_data(force=True)["prices"],
                    "price_source_label": "Каталог + ваши цены",
                })
            except (ValueError, TypeError) as exc:
                return self._send(400, {"error": str(exc)})
        if path == "/api/prices/refresh":
            meta = price_data(force=True)
            return self._send(200, {
                "price_source": meta["source"],
                "price_source_label": meta["source_label"],
                "price_updated_at": meta["updated_at"],
                "price_warning": meta["warning"],
                "prices": meta["prices"],
            })
        if path == "/api/prices/reset":
            StaticCatalogProvider.reset_overrides()
            _PRICE_CACHE["meta"] = None
            return self._send(200, {"ok": True, "prices": price_data(force=True)["prices"]})
        return self._send(404, {"error": "Неизвестный метод"})

    def do_PUT(self):
        path = urlparse(self.path).path
        body = self._read_json()
        if not self._auth_ok(body):
            return self._send(401, {"error": "Не удалось проверить данные Telegram"})
        if path == "/api/prices":
            try:
                StaticCatalogProvider.save_override(
                    str(body.get("store_id")),
                    str(body.get("product_id")),
                    float(body.get("price")),
                )
                _PRICE_CACHE["meta"] = None
                return self._send(200, {"ok": True, "prices": price_data(force=True)["prices"]})
            except (ValueError, TypeError) as exc:
                return self._send(400, {"error": str(exc)})
        return self._send(404, {"error": "Неизвестный метод"})


def main():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Готово: http://localhost:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nОстановлено", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
