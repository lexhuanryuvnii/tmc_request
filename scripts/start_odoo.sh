#!/bin/bash
# Скрипт запуска Odoo сервера (режим разработки)
# Использование: ./start_odoo.sh
#
# Настройка через переменные окружения (опционально):
#   ODOO_CONF   - путь к odoo.conf (по умолчанию: odoo.conf в корне репозитория)
#   ODOO_BIN    - путь к odoo-bin  (по умолчанию: ищется в ../odoo/odoo-bin, ./odoo-bin или в PATH)
#   ODOO_VENV   - путь к каталогу виртуального окружения (по умолчанию: venv/ в корне репозитория)
#   ODOO_PORT   - порт (по умолчанию: 8069)
#   ODOO_LOG    - файл лога (по умолчанию: odoo_server.log рядом со скриптом)

set -e

# Корень репозитория (родительский каталог scripts/)
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

# --- Пути к odoo-bin ---
if [ -n "$ODOO_BIN" ]; then
    :
elif [ -x "./odoo-bin" ]; then
    ODOO_BIN="./odoo-bin"
elif [ -x "../odoo/odoo-bin" ]; then
    ODOO_BIN="../odoo/odoo-bin"
elif command -v odoo-bin >/dev/null 2>&1; then
    ODOO_BIN="$(command -v odoo-bin)"
else
    echo "❌ Не найден odoo-bin."
    echo "   Укажите путь: export ODOO_BIN=/путь/к/odoo-bin"
    exit 1
fi

# --- Конфигурация ---
CONF="${ODOO_CONF:-$REPO_ROOT/odoo.conf}"
if [ ! -f "$CONF" ]; then
    echo "❌ Не найден файл конфигурации: $CONF"
    echo "   Скопируйте пример:  cp odoo.conf.example odoo.conf"
    echo "   и укажите пути к addons своей машины."
    exit 1
fi

# --- Лог и PID ---
LOG="${ODOO_LOG:-/tmp/tmc_request_odoo.log}"
PIDFILE="${ODOO_PID:-/tmp/tmc_request_odoo.pid}"
PORT="${ODOO_PORT:-8069}"
mkdir -p "$(dirname "$LOG")"

echo "🚀 Запуск Odoo сервера..."
echo "Конфигурация: $CONF"
echo "Порт: $PORT"
echo "Режим: development (--dev=reload,qweb,werkzeug,xml)"
echo ""

# Активируем виртуальное окружение, если оно есть
if [ -z "$ODOO_VENV" ] && [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
elif [ -n "$ODOO_VENV" ] && [ -f "$ODOO_VENV/bin/activate" ]; then
    source "$ODOO_VENV/bin/activate"
fi

# Запускаем сервер в фоне
nohup "$ODOO_BIN" -c "$CONF" --dev=reload,qweb,werkzeug,xml > "$LOG" 2>&1 &
echo $! > "$PIDFILE"

sleep 3

if ps -p "$(cat "$PIDFILE")" > /dev/null; then
    echo "✅ Odoo сервер запущен"
    echo "PID: $(cat "$PIDFILE")"
    echo "Лог: $LOG"
    echo ""
    echo "📍 Доступ: http://localhost:$PORT"
    echo "👤 Логин: admin / Пароль: <пароль, заданный при создании базы>"
    echo ""
    echo "Для остановки сервера: ./stop_odoo.sh"
else
    echo "❌ Ошибка при запуске сервера"
    echo "Проверьте лог: $LOG"
    exit 1
fi
