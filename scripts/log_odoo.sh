#!/bin/bash
# Просмотр лога Odoo сервера
# Использование: ./log_odoo.sh [количество_строк]
# Пример: ./log_odoo.sh 100
#
# Переменные окружения (опционально):
#   ODOO_LOG - путь к файлу лога (по умолчанию: /tmp/tmc_request_odoo.log)

LINES="${1:-50}"
LOG="${ODOO_LOG:-/tmp/tmc_request_odoo.log}"

if [ ! -f "$LOG" ]; then
    echo "❌ Лог-файл не найден: $LOG"
    exit 1
fi

echo "📝 Лог Odoo ($LOG), последние $LINES строк:"
echo "========================================"
tail -n "$LINES" "$LOG"
