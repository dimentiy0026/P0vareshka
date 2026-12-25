"""Telegram-бот для Mini App «Поварёшка» (stdlib, без зависимостей).

Запуск:
  BOT_TOKEN=... WEBAPP_URL=https://... python bot/bot.py

Бот умеет:
  * /start, /меню — кнопка открытия Mini App;
  * текстовый запрос «6 гостей 5000 Магнит» — подбор прямо в чате;
  * /статус — источник цен;
  * /помощь — справка.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "server"))

from catalog import STORES, STORES_BY_ID
from engine import recommend
from providers import get_provider

API = "https://api.telegram.org/bot"


def load_config() -> dict:
    cfg_file = ROOT / "config.json"
    cfg = {}
    if cfg_file.exists():
        try:
            cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
        except ValueError:
            cfg = {}
    return cfg


class Telegram:
    def __init__(self, token: str):
        self.token = token
        self.url = API + token

    def call(self, method: str, payload: dict | None = None, timeout: int = 40):
        data = json.dumps(payload or {}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.url}/{method}", data=data,
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def send_message(self, chat_id, text: str, reply_markup: dict | None = None):
        payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        return self.call("sendMessage", payload, timeout=15)

    def send_photo(self, chat_id, photo_url: str, caption: str, reply_markup: dict | None = None):
        payload = {"chat_id": chat_id, "photo": photo_url, "caption": caption, "parse_mode": "HTML"}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        return self.call("sendPhoto", payload, timeout=20)


def webapp_keyboard(webapp_url: str, text: str = "🍳 Открыть Поварёшку") -> dict:
    if not webapp_url:
        return {}
    return {"inline_keyboard": [[{"text": text, "web_app": {"url": webapp_url}}]]}


def parse_request(text: str) -> tuple[int, int, str, dict]:
    """Из текста вида «6 гостей 5000 Магнит» достаём параметры подбора."""
    lower = text.lower()
    guests = 4
    m = re.search(r"(\d{1,2})\s*(?:гост|чел|персон)", lower)
    if m:
        guests = max(1, min(20, int(m.group(1))))

    budget = 2000
    m = re.search(r"(\d{3,6})\s*(?:₽|руб|р\b)?", lower)
    if m:
        budget = max(100, min(100000, int(m.group(1))))

    store_id = "pyaterochka"
    aliases = {
        "пятерочка": "pyaterochka", "пятёрочка": "pyaterochka", "x5": "pyaterochka",
        "магнит": "magnit", "лента": "lenta", "вкусвилл": "vkusvill", "вкусвил": "vkusvill",
    }
    for alias, sid in aliases.items():
        if alias in lower:
            store_id = sid
            break

    filters = {}
    if any(word in lower for word in ("новогодн", "праздник", "🎄")):
        filters["holiday"] = True
    if "с майонезом" in lower or "с маянезом" in lower:
        filters["salad_mayo"] = True
    elif "без майонеза" in lower or "без маянеза" in lower:
        filters["salad_nomayo"] = True
    return guests, budget, store_id, filters


def fmt(value) -> str:
    return f"{int(round(value)):,}".replace(",", " ")


def format_reply(result: dict) -> str:
    store = STORES_BY_ID[result["store_id"]]["name"]
    holiday = bool(result.get("holiday"))
    heading = "🎄 <b>Новогодний стол</b>" if holiday else "🍽️ <b>Подбор блюд</b>"
    lines = [
        f"{heading} на {result['guests']} чел. · {store} · бюджет {fmt(result['budget'])} ₽",
        "",
    ]
    if result["menus"]:
        menu = result["menus"][0]
        names = ", ".join(i["title"] for i in menu["items"])
        lines.append(f"🍽️ <b>Готовый стол за {fmt(menu['cost'])} ₽</b>: {names}")
        lines.append(f"   Осталось {fmt(menu['left'])} ₽")
    if result["recipes"]:
        lines.append("")
        lines.append("Топ блюд по бюджету:")
        for item in result["recipes"][:3]:
            mark = "✅" if item["fits"] else "⛔"
            lines.append(f"{mark} {item['emoji']} {item['title']} — {fmt(item['cost'])} ₽")
    extra = result.get("holiday_extras") or []
    if extra:
        lines.append("")
        lines.append("🍊 К столу: " + ", ".join(f"{x['emoji']} {x['title']} {fmt(x['cost'])} ₽" for x in extra))
    lines.append("")
    lines.append("Откройте приложение для полного чека и списка покупок 👇")
    return "\n".join(lines)


def handle_message(bot: Telegram, message: dict, webapp_url: str):
    chat_id = message["chat"]["id"]
    text = (message.get("text") or "").strip()
    lower = text.lower()
    keyboard = webapp_keyboard(webapp_url)

    if lower in ("/start", "/меню", "/menu"):
        welcome = (
            "🍳 <b>Поварёшка</b> — что приготовить на ваш бюджет\n\n"
            "114 рецептов с фото для каждого дня и праздничный стол на выбор: "
            "гости, магазин, бюджет → точный чек и список покупок.\n\n"
            "Можно просто написать: <i>«4 гостя, 2000 ₽, Магнит»</i> или "
            "<i>«новогодний стол на 6 гостей 5000 ₽»</i> — подберу прямо здесь."
        )
        return bot.send_message(chat_id, welcome, keyboard)

    if lower in ("/помощь", "/help"):
        return bot.send_message(
            chat_id,
            "📖 Как пользоваться:\n"
            "• Откройте Mini App по кнопке ниже и задайте гостей, магазин и бюджет.\n"
            "• Или напишите в чат: <i>«4 гостя 3000 Пятёрочка»</i>, <i>«8 гостей 8000 Лента»</i>.\n"
            "• Новогодний стол: <i>«новогодний стол на 6 гостей 5000 ₽»</i>, можно добавить "
            "<i>«с майонезом»</i> или <i>«без майонеза»</i>.\n"
            "• /статус — откуда берутся цены.",
            keyboard,
        )

    if lower in ("/статус", "/status"):
        meta = get_provider().get_prices()
        warning = f"\n\n⚠️ {meta['warning']}" if meta.get("warning") else ""
        return bot.send_message(
            chat_id,
            f"💰 Источник цен: <b>{meta['source_label']}</b>\n"
            f"Обновлено: {meta['updated_at']}{warning}",
            keyboard,
        )

    if text.startswith("/"):
        return bot.send_message(chat_id, "Не знаю такой команды. Напишите /помощь 🙂", keyboard)

    # Обычный текст — пытаемся разобрать как запрос на подбор.
    if not re.search(r"\d", text):
        return bot.send_message(
            chat_id,
            "Напишите, например: <i>«6 гостей, 5000 ₽, Магнит»</i> — и я подберу блюда 🎄",
            keyboard,
        )

    try:
        guests, budget, store_id, filters = parse_request(text)
        prices = get_provider().get_prices()["prices"]
        result = recommend(guests, store_id, budget, prices, filters=filters)
        caption = format_reply(result)
        photo = next((r.get("photo") for r in result["recipes"] if r["fits"] and r.get("photo")), None)
        if photo and webapp_url:
            full_photo = webapp_url.rstrip("/") + photo
            try:
                return bot.send_photo(chat_id, full_photo, caption, keyboard)
            except Exception as exc:
                print(f"Фото не отправлено: {exc}, шлём текст", flush=True)
        return bot.send_message(chat_id, caption, keyboard)
    except Exception as exc:  # не роняем polling из-за одного сообщения
        print(f"Ошибка подбора: {exc}", flush=True)
        return bot.send_message(chat_id, "Не получилось посчитать, попробуйте ещё раз 🙂", keyboard)


def main():
    token = os.getenv("BOT_TOKEN") or load_config().get("bot_token", "")
    cfg = load_config()
    webapp_url = os.getenv("WEBAPP_URL") or cfg.get("webapp_url", "")
    if not token:
        print("Задайте BOT_TOKEN (или bot_token в config.json)", file=sys.stderr)
        sys.exit(1)
    if not webapp_url:
        print("⚠️ WEBAPP_URL не задан — кнопка Mini App будет отключена", flush=True)

    bot = Telegram(token)
    try:
        me = bot.call("getMe", timeout=15)
        username = me.get("result", {}).get("username", "?")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(
            f"Не удалось связаться с api.telegram.org: {exc}\n"
            "Проверьте интернет/VPN или запустите бота на сервере/телефоне с доступом к Telegram.",
            file=sys.stderr,
        )
        sys.exit(1)
    print(f"Бот @{username} запущен. WEBAPP_URL={webapp_url or 'не задан'}", flush=True)
    if webapp_url.startswith("https://"):
        try:
            bot.call("setChatMenuButton", {
                "menu_button": {
                    "type": "web_app",
                    "text": "🍳 Поварёшка",
                    "web_app": {"url": webapp_url},
                }
            }, timeout=15)
            print("✓ Кнопка Mini App в меню чата установлена", flush=True)
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            print(f"⚠️ Не удалось установить кнопку меню: {exc}", flush=True)

    offset = None
    while True:
        try:
            updates = bot.call("getUpdates", {
                "offset": offset,
                "timeout": 30,
                "allowed_updates": ["message"],
            }, timeout=40).get("result", [])
            for update in updates:
                offset = update["update_id"] + 1
                msg = update.get("message")
                if msg and msg.get("text"):
                    try:
                        handle_message(bot, msg, webapp_url)
                    except Exception as exc:
                        print(f"Ошибка отправки: {exc}", flush=True)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            print(f"Сеть: {exc}, повтор через 3с", flush=True)
            time.sleep(3)
        except KeyboardInterrupt:
            print("\nБот остановлен", flush=True)
            break


if __name__ == "__main__":
    main()
