"""Проверка подписи initData Telegram Mini App (https://core.telegram.org/bots/webapps)."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
from urllib.parse import parse_qsl


def validate_init_data(init_data: str, bot_token: str | None = None, max_age: int = 86400) -> dict | None:
    """Возвращает разобранные данные пользователя при валидной подписи, иначе None.

    Если BOT_TOKEN не задан, проверка отключается (удобно для локальной разработки).
    """
    bot_token = bot_token or os.getenv("BOT_TOKEN")
    if not bot_token:
        return None
    if not init_data:
        return None

    pairs = parse_qsl(init_data, keep_blank_values=True)
    data = dict(pairs)
    received_hash = data.pop("hash", None)
    if not received_hash:
        return None

    auth_date = data.get("auth_date")
    if auth_date and (time.time() - int(auth_date)) > max_age:
        return None

    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(pairs) if key != "hash")
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    calculated = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calculated, received_hash):
        return None

    try:
        return json.loads(data.get("user", "{}"))
    except ValueError:
        return {}
