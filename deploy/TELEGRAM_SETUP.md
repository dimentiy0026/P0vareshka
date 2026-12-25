# Запуск бота и Mini App «Поварёшка» с телефона

С компьютера `api.telegram.org` недоступен, поэтому бот запускается на телефоне в Termux — там Telegram работает. Токен уже лежит в `config.json` внутри архива.

## 1. Перенести проект на телефон

Скачайте `grocery-chef.zip` на телефон (отправьте себе в Telegram, через USB или облако) и распакуйте в любую папку, например `~/grocery-chef`.

Файл `config.json` содержит токен бота — никому его не пересылайте.

## 2. Установить Termux и запустить

Установите Termux (F-Droid или Google Play), откройте и выполните по очереди:

```sh
termux-setup-storage
pkg update -y && pkg install -y curl python unzip
cd ~
unzip -o "storage/emulated/0/Download/grocery-chef.zip"
cd grocery-chef
sh deploy/termux.sh
```

Скрипт сам:
1. поднимет сервер Mini App на `localhost:8000`;
2. поднимет HTTPS-туннель Cloudflare и получит адрес вида `https://xxxx.trycloudflare.com`;
3. проверит токен и установит кнопку «🍳 Поварёшка» в меню чата бота;
4. запустит бота (long polling).

После строки `✓ Готово!` откройте бота в Telegram и нажмите кнопку меню.

## 3. Как дать доступ другим

Просто отправьте им ссылку на бота (`@имя_бота`), которую напечатает `bot/setup.py`, или ссылку на Mini App из вывода скрипта.

> Адрес туннеля меняется при каждом перезапуске и работает, пока открыт Termux.
> Чтобы адрес был постоянным и бот работал круглосуточно, разверните папку `grocery-chef` на VPS/Render/Railway с доступом к Telegram — код уже готов к запуску одной командой `python server/app.py` + `python bot/bot.py`.

## Полезное

- Перезапуск: `sh deploy/termux.sh`
- Логи: `server.log`, `tunnel.log`, `bot.log` в папке проекта
- Остановить: `pkill -f "server/app.py"; pkill -f "bot/bot.py"; pkill -f "bin/cloudflared tunnel"`
- Чтобы скрипт прислал вам тестовое сообщение со ссылкой: `ADMIN_CHAT_ID=ваш_chat_id sh deploy/termux.sh`
