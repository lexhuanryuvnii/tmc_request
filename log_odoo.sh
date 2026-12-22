#!/bin/bash
# Скрипт просмотра лога Odoo сервера
# Использование: ./log_odoo.sh [количество_строк]

LINES=${1:-50}

if [ -f /tmp/opencode/odoo_server.log ]; then
    echo "📝 Лог Odoo сервера (последние $LINES строк):"
    echo ""
    tail -n $LINES /tmp/opencode/odoo_server.log
else
    echo "❌ Лог файл не найден: /tmp/opencode/odoo_server.log"
fi
