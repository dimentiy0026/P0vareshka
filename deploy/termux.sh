#!/data/data/com.termux/files/usr/bin/sh
# «Поварёшка» на Android в Termux: сервер Mini App + HTTPS-туннель + бот + кнопка меню.
#
# Запуск:
#   sh deploy/termux.sh                 # токен берётся из config.json
#   sh deploy/termux.sh <BOT_TOKEN>     # или передать токен явно
#   ADMIN_CHAT_ID=123456 sh deploy/termux.sh   # пришлёт тестовое сообщение с ссылкой

set -e
cd "$(dirname "$0")/.."
APP_DIR=$(pwd)
mkdir -p "$HOME/bin" data

command -v python >/dev/null 2>&1 || {
  echo "Устанавливаем Python..."
  pkg update -y && pkg install -y python openssh
}

case "$(uname -m)" in
  aarch64|arm64) ARCH=arm64 ;;
  armv7l|arm)    ARCH=arm ;;
  i686)          ARCH=386 ;;
  *)             ARCH=amd64 ;;
esac

CLOUDFLARED="$HOME/bin/cloudflared"
if [ ! -x "$CLOUDFLARED" ]; then
  echo "Скачиваем cloudflared ($ARCH)…"
  curl -fL --retry 3 -o "$CLOUDFLARED" \
    "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-$ARCH" \
    || curl -fL --retry 3 -o "$CLOUDFLARED" \
    "https://github.com/cloudflare/cloudflared/releases/download/2025.1.0/cloudflared-linux-$ARCH"
  chmod +x "$CLOUDFLARED"
fi

# Токен из аргумента, переменной окружения или config.json.
TOKEN="${1:-${BOT_TOKEN:-}}"
if [ -z "$TOKEN" ] && [ -f config.json ]; then
  TOKEN=$(python -c 'import json;print(json.load(open("config.json",encoding="utf-8")).get("bot_token",""))' 2>/dev/null || true)
fi

echo "Останавливаем прежние запуски…"
pkill -f "server/app.py" 2>/dev/null || true
pkill -f "bot/bot.py" 2>/dev/null || true
pkill -f "bin/cloudflared tunnel" 2>/dev/null || true
sleep 1

echo "Запускаем сервер Mini App на :8000…"
nohup python server/app.py > "$APP_DIR/server.log" 2>&1 &
sleep 2

echo "Поднимаем HTTPS-туннель…"
: > "$APP_DIR/tunnel.log"
nohup "$CLOUDFLARED" tunnel --no-autoupdate --protocol http2 --url http://localhost:8000 \
  > "$APP_DIR/tunnel.log" 2>&1 &

URL=""
i=0
while [ "$i" -lt 60 ]; do
  URL=$(grep -oE 'https://[a-zA-Z0-9.-]+\.trycloudflare\.com' "$APP_DIR/tunnel.log" | head -1 || true)
  [ -n "$URL" ] && break
  sleep 1
  i=$((i + 1))
done

if [ -z "$URL" ]; then
  echo "cloudflared не поднялся, пробуем запасной туннель через ssh (localhost.run)…"
  : > "$APP_DIR/tunnel2.log"
  nohup ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 \
    -R 80:localhost:8000 nokey@localhost.run > "$APP_DIR/tunnel2.log" 2>&1 &
  i=0
  while [ "$i" -lt 60 ]; do
    URL=$(grep -oE 'https://[a-zA-Z0-9.-]+\.(lhr\.life|localhost\.run)' "$APP_DIR/tunnel2.log" | head -1 || true)
    [ -n "$URL" ] && break
    sleep 1
    i=$((i + 1))
  done
fi

if [ -z "$URL" ]; then
  echo "Туннель не поднялся. Логи:"
  tail -30 "$APP_DIR/tunnel.log" 2>/dev/null || true
  tail -30 "$APP_DIR/tunnel2.log" 2>/dev/null || true
  exit 1
fi
echo "Mini App: $URL"

python - "$URL" "$TOKEN" <<'PY'
import json, sys
from pathlib import Path
p = Path("config.json")
cfg = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
cfg["webapp_url"] = sys.argv[1]
if sys.argv[2]:
    cfg["bot_token"] = sys.argv[2]
p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
PY

if [ -n "$TOKEN" ]; then
  echo "Проверяем токен и ставим кнопку Mini App в меню чата…"
  if python bot/setup.py "$TOKEN" "$URL" "${ADMIN_CHAT_ID:-}"; then
    echo "Запускаем бота…"
    BOT_TOKEN="$TOKEN" WEBAPP_URL="$URL" nohup python bot/bot.py > "$APP_DIR/bot.log" 2>&1 &
    sleep 2
    echo "Лог бота: $APP_DIR/bot.log"
  else
    echo "Не удалось подключиться к Telegram. Проверьте интернет на телефоне."
    echo "Токен и ссылка сохранены в config.json — можно повторить: sh deploy/termux.sh"
    exit 1
  fi
else
  echo "BOT_TOKEN не найден — бот не запущен (Mini App уже работает)."
fi

echo ""
echo "✓ Готово! Откройте вашего бота в Telegram и нажмите кнопку меню «Поварёшка»."
echo "  Ссылка для тестирования: $URL"
echo "  Логи: server.log / tunnel.log / bot.log"
