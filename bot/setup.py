"""Автоподключение Mini App к боту: проверяет токен и ставит кнопку меню.

Использование:
  python bot/setup.py <BOT_TOKEN> <HTTPS_WEBAPP_URL> [CHAT_ID]

Можно также задать переменные BOT_TOKEN, WEBAPP_URL, ADMIN_CHAT_ID.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.telegram.org/bot"
ROOT = Path(__file__).resolve().parent.parent


def load_config() -> dict:
    cfg_file = ROOT / "config.json"
    if cfg_file.exists():
        try:
            return json.loads(cfg_file.read_text(encoding="utf-8"))
        except ValueError:
            return {}
    return {}


def call(token: str, method: str, payload: dict | None = None) -> dict:
    req = urllib.request.Request(
        f"{API}{token}/{method}",
        data=json.dumps(payload or {}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    cfg = load_config()
    token = sys.argv[1] if len(sys.argv) > 1 else os.getenv("BOT_TOKEN") or cfg.get("bot_token", "")
    url = sys.argv[2] if len(sys.argv) > 2 else os.getenv("WEBAPP_URL") or cfg.get("webapp_url", "")
    chat_id = sys.argv[3] if len(sys.argv) > 3 else os.getenv("ADMIN_CHAT_ID", "")
    if not token or not url:
        print("Нужны BOT_TOKEN (или bot_token в config.json) и HTTPS-адрес приложения", file=sys.stderr)
        sys.exit(1)
    if not url.startswith("https://"):
        print("Telegram требует HTTPS для Mini App", file=sys.stderr)
        sys.exit(1)

    try:
        me = call(token, "getMe")["result"]
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"Не удалось связаться с api.telegram.org: {exc}\nПроверьте интернет/VPN.", file=sys.stderr)
        sys.exit(1)
    print(f"✓ Токен верный: @{me['username']} ({me['first_name']})")

    menu = call(token, "setChatMenuButton", {
        "menu_button": {
            "type": "web_app",
            "text": "🍳 Поварёшка",
            "web_app": {"url": url},
        }
    })
    print("✓ Кнопка меню установлена:", "ok" if menu.get("ok") else menu)

    if chat_id:
        msg = call(token, "sendMessage", {
            "chat_id": chat_id,
            "text": "🍳 Поварёшка готова! Откройте кнопку меню или напишите «4 гостя, 2000 ₽, Магнит».",
            "reply_markup": {"inline_keyboard": [[
                {"text": "🎄 Открыть новогодний стол", "web_app": {"url": url}}
            ]]},
        })
        print("✓ Тестовое сообщение отправлено:", "ok" if msg.get("ok") else msg)


if __name__ == "__main__":
    main()
