FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY . .
EXPOSE 8000
# Один контейнер поднимает и Mini App-сервер, и бота.
CMD ["sh", "-c", "python server/app.py & python bot/bot.py & wait"]
