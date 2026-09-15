#!/bin/bash
# Переходимо в папку скрипта
cd "$(dirname "$0")"

# Перевірка venv
if [ ! -d "venv" ]; then
    echo "❌ Помилка: Папка venv не знайдена. Запусти ./setup.sh"
    exit 1
fi

# Створення папки для логів
mkdir -p logs

echo "⚙️  Очищення старих процесів..."
pkill -f dashboard.py
pkill -f bot_handler.py

source venv/bin/activate

echo "📊 Запуск Dashboard..."
python3 dashboard.py > logs/dashboard.log 2>&1 &

echo "🤖 Запуск Telegram Bot Handler..."
python3 bot_handler.py > logs/bot.log 2>&1 &

echo "🛡️  Запуск Головного двигуна SOAR..."
python3 main.py
