#!/bin/bash
# Скрипт остановки Odoo сервера
# Использование: ./stop_odoo.sh
#
# Переменные окружения (опционально):
#   ODOO_PID - путь к PID-файлу (по умолчанию: /tmp/tmc_request_odoo.pid)

PIDFILE="${ODOO_PID:-/tmp/tmc_request_odoo.pid}"
LOG="${ODOO_LOG:-/tmp/tmc_request_odoo.log}"

echo "🛑 Остановка Odoo сервера..."

if [ -f "$PIDFILE" ]; then
    PID=$(cat "$PIDFILE")

    if ps -p $PID > /dev/null 2>&1; then
        kill $PID
        sleep 2

        if ps -p $PID > /dev/null 2>&1; then
            echo "⚠️  Процесс не завершился, принудительная остановка..."
            kill -9 $PID
            sleep 1
        fi

        echo "✅ Odoo сервер остановлен (PID: $PID)"
    else
        echo "ℹ️  Сервер уже остановлен (PID: $PID)"
    fi

    rm -f "$PIDFILE"
else
    # Если PID файла нет, ищем все процессы odoo-bin
    PIDS=$(ps aux | grep "odoo-bin" | grep -v grep | awk '{print $2}')

    if [ -z "$PIDS" ]; then
        echo "ℹ️  Odoo сервер не запущен"
    else
        echo "$PIDS" | xargs kill
        sleep 2

        REMAINING=$(ps aux | grep "odoo-bin" | grep -v grep | awk '{print $2}')

        if [ ! -z "$REMAINING" ]; then
            echo "⚠️  Принудительная остановка..."
            echo "$REMAINING" | xargs kill -9
            sleep 1
        fi

        echo "✅ Все процессы Odoo остановлены"
    fi
fi

echo ""
echo "📝 Лог сервера: $LOG"
echo "Для перезапуска: ./restart_odoo.sh"
