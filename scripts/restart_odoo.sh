#!/bin/bash
# Перезапуск Odoo сервера (stop + start)
# Использование: ./restart_odoo.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

"$SCRIPT_DIR/stop_odoo.sh"
sleep 2
"$SCRIPT_DIR/start_odoo.sh"
