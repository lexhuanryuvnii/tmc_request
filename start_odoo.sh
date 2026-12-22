#!/bin/bash
# Скрипт запуска Odoo сервера
# Использование: ./start_odoo.sh

cd /home/sazhinav/odoo-dev

echo "🚀 Запуск Odoo сервера..."
echo "Конфигурация: odoo.conf"
echo "Порт: 8069"
echo "Режим: development (--dev=reload,qweb,werkzeug,xml)"
echo ""

# Активируем виртуальное окружение
source venv/bin/activate

# Запускаем сервер в фоне
nohup ./odoo-server/odoo-bin -c odoo.conf --dev=reload,qweb,werkzeug,xml > /tmp/opencode/odoo_server.log 2>&1 &

# Сохраняем PID
echo $! > /tmp/opencode/odoo_server.pid

# Ждём немного для инициализации
sleep 3

# Проверяем, что сервер запустился
if ps -p $(cat /tmp/opencode/odoo_server.pid) > /dev/null; then
    echo "✅ Odoo сервер запущен"
    echo "PID: $(cat /tmp/opencode/odoo_server.pid)"
    echo "Лог: /tmp/opencode/odoo_server.log"
    echo ""
    echo "📍 Доступ: http://localhost:8069"
    echo "📊 База данных: test_tmc_demo"
    echo "👤 Логин: admin / Пароль: admin"
    echo ""
    echo "Для остановки сервера: ./stop_odoo.sh"
else
    echo "❌ Ошибка при запуске сервера"
    echo "Проверьте лог: /tmp/opencode/odoo_server.log"
    exit 1
fi
