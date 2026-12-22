#!/bin/bash
# Скрипт перезапуска Odoo сервера
# Использование: ./restart_odoo.sh

echo "🔄 Перезапуск Odoo сервера..."
echo ""

# Останавливаем
./stop_odoo.sh

echo ""
sleep 2

# Запускаем
./start_odoo.sh
