#!/bin/bash
# Скрипт остановки Odoo сервера
# Использование: ./stop_odoo.sh

echo "🛑 Остановка Odoo сервера..."

# Пробуем остановить по PID файлу
if [ -f /tmp/opencode/odoo_server.pid ]; then
    PID=$(cat /tmp/opencode/odoo_server.pid)
    
    if ps -p $PID > /dev/null 2>&1; then
        kill $PID
        sleep 2
        
        # Проверяем, что процесс завершился
        if ps -p $PID > /dev/null 2>&1; then
            echo "⚠️  Процесс не завершился, принудительная остановка..."
            kill -9 $PID
            sleep 1
        fi
        
        echo "✅ Odoo сервер остановлен (PID: $PID)"
    else
        echo "ℹ️  Сервер уже остановлен (PID: $PID)"
    fi
    
    # Удаляем PID файл
    rm -f /tmp/opencode/odoo_server.pid
else
    # Если PID файла нет, ищем все процессы odoo-bin
    PIDS=$(ps aux | grep "odoo-bin" | grep -v grep | awk '{print $2}')
    
    if [ -z "$PIDS" ]; then
        echo "ℹ️  Odoo сервер не запущен"
    else
        echo "$PIDS" | xargs kill
        sleep 2
        
        # Проверяем, остались ли процессы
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
echo "📝 Лог сервера: /tmp/opencode/odoo_server.log"
echo "Для перезапуска: ./start_odoo.sh"
