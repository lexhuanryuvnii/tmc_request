#!/bin/bash
# Скрипт статуса Odoo сервера
# Использование: ./status_odoo.sh

echo "📊 Статус Odoo сервера:"
echo ""

# Проверяем процессы
PIDS=$(ps aux | grep "odoo-bin" | grep -v grep | awk '{print $2}')

if [ -z "$PIDS" ]; then
    echo "❌ Odoo сервер НЕ запущен"
    echo ""
    echo "Для запуска: ./start_odoo.sh"
else
    echo "✅ Odoo сервер ЗАПУЩЕН"
    echo ""
    echo "Процессы:"
    ps aux | grep "odoo-bin" | grep -v grep
    
    echo ""
    echo "PID файлы:"
    if [ -f /tmp/opencode/odoo_server.pid ]; then
        echo "  /tmp/opencode/odoo_server.pid: $(cat /tmp/opencode/odoo_server.pid)"
    else
        echo "  PID файл не найден"
    fi
    
    echo ""
    echo "Порт 8069:"
    if netstat -tlnp 2>/dev/null | grep -q ":8069"; then
        echo "  ✅ Порт занят (сервер работает)"
    else
        echo "  ⚠️  Порт свободен"
    fi
    
    echo ""
    echo "Последние строки лога:"
    if [ -f /tmp/opencode/odoo_server.log ]; then
        tail -5 /tmp/opencode/odoo_server.log
    else
        echo "  Лог не найден"
    fi
fi

echo ""
echo "Для остановки: ./stop_odoo.sh"
echo "Для перезапуска: ./restart_odoo.sh"
