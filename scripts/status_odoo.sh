#!/bin/bash
# Проверка статуса Odoo сервера
# Использование: ./status_odoo.sh
#
# Переменные окружения (опционально):
#   ODOO_PID - путь к PID-файлу (по умолчанию: /tmp/tmc_request_odoo.pid)
#   ODOO_PORT - порт для проверки (по умолчанию: 8069)

PIDFILE="${ODOO_PID:-/tmp/tmc_request_odoo.pid}"
LOG="${ODOO_LOG:-/tmp/tmc_request_odoo.log}"
PORT="${ODOO_PORT:-8069}"

echo "📊 Статус Odoo сервера"
echo "======================"

if [ -f "$PIDFILE" ]; then
    PID=$(cat "$PIDFILE")
    if ps -p $PID > /dev/null 2>&1; then
        echo "✅ Сервер запущен"
        echo "PID: $PID"
        echo ""
        echo "Процесс:"
        ps -p $PID -o pid,ppid,etime,cmd --no-headers 2>/dev/null || ps -p $PID
    else
        echo "❌ Сервер НЕ запущен (PID-файл устарел)"
        rm -f "$PIDFILE"
    fi
else
    # Проверяем по процессам
    PIDS=$(ps aux | grep "odoo-bin" | grep -v grep | awk '{print $2}')

    if [ -z "$PIDS" ]; then
        echo "❌ Сервер не запущен"
    else
        echo "✅ Сервер запущен (найдены процессы: $PIDS)"
    fi
fi

echo ""
echo "Порт $PORT:"
if command -v lsof >/dev/null 2>&1; then
    lsof -i :$PORT 2>/dev/null | head -5 || echo "  порт свободен"
elif command -v ss >/dev/null 2>&1; then
    ss -tlnp 2>/dev/null | grep ":$PORT " || echo "  порт свободен"
else
    echo "  (lsof/ss недоступны — не могу проверить)"
fi

if [ -f "$LOG" ]; then
    echo ""
    echo "Последние строки лога ($LOG):"
    tail -10 "$LOG"
fi
