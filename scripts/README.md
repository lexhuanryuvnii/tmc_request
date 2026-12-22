# Скрипты управления Odoo

В этой папке находятся готовые скрипты для управления сервером Odoo during разработки и тестирования.

## 📋 Список скриптов

| Скрипт | Описание |
|--------|----------|
| `start_odoo.sh` | Запуск Odoo сервера в фоне |
| `stop_odoo.sh` | Остановка Odoo сервера |
| `restart_odoo.sh` | Перезапуск сервера (stop + start) |
| `status_odoo.sh` | Проверка статуса сервера |
| `log_odoo.sh` | Просмотр лога сервера |

## 🚀 Быстрый старт

```bash
# Перейдите в папку scripts
cd scripts

# Запустите сервер
./start_odoo.sh

# Откройте браузер: http://localhost:8069

# Когда нужно остановить
./stop_odoo.sh
```

## 🌍 Переменные окружения

Все скрипты **портативны** и автоматически определяют корень репозитория из своего местоположения. 
Вы можете переопределить пути через переменные окружения:

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `ODOO_BIN` | `<repo_root>/odoo-server/odoo-bin` | Путь к odoo-bin |
| `ODOO_CONF` | `<repo_root>/odoo.conf` | Путь к конфигу Odoo |
| `ODOO_VENV` | `<repo_root>/venv/bin/activate` | Путь к активации venv |
| `ODOO_PORT` | `8069` | Порт сервера |
| `ODOO_LOG` | `/tmp/tmc_request_odoo.log` | Путь к логу |
| `ODOO_PID` | `/tmp/tmc_request_odoo.pid` | Путь к PID файлу |

**Пример использования:**
```bash
# Запустить на другом порту с другим конфигом
ODOO_PORT=8070 ODOO_CONF=/path/to/other.conf ./start_odoo.sh

# Использовать систему Python вне venv
ODOO_VENV="" ./start_odoo.sh  # Пустая строка отключает venv
```

## 📖 Подробное описание

### start_odoo.sh

Запускает Odoo сервер в фоновом режиме.

**Что делает:**
- Автоматически определяет корень репозитория из расположения скрипта
- Активирует виртуальное окружение Python (если задано `ODOO_VENV`)
- Запускает Odoo с параметрами `--dev=reload,qweb,werkzeug,xml`
- Сохраняет PID процесса в `/tmp/tmc_request_odoo.pid`
- Логи пишет в `/tmp/tmc_request_odoo.log`

**Параметры запуска:**
- Порт: `8069` (можно переопределить через `ODOO_PORT`)
- Режим разработки: autoreload, qweb templates, werkzeug debugger, XML views
- Конфигурация: `odoo.conf` в корне репозитория (или `ODOO_CONF`)

**Использование:**
```bash
# Стандартный запуск
./start_odoo.sh

# С другими параметрами
ODOO_PORT=8070 ODOO_CONF=/path/to/config.conf ./start_odoo.sh
```

### stop_odoo.sh

Останавливает Odoo сервер.

**Что делает:**
- Находит процесс по PID файлу
- Аккуратно останавливает процесс (SIGTERM)
- Если не помогло — принудительная остановка (SIGKILL)
- Удаляет PID файл

**Использование:**
```bash
./stop_odoo.sh
```

### restart_odoo.sh

Перезапускает сервер (остановка + запуск).

**Что делает:**
- Останавливает сервер (`stop_odoo.sh`)
- Ждёт 2 секунды
- Запускает сервер заново (`start_odoo.sh`)

**Используйте когда:**
- Изменили код модуля
- Обновили модуль через `-u`
- Хотите очистить сессию

**Использование:**
```bash
./restart_odoo.sh
```

### status_odoo.sh

Показывает статус сервера.

**Что показывает:**
- Запущен ли сервер
- PID процессы
- Занят ли порт 8069
- Последние строки лога

**Использование:**
```bash
./status_odoo.sh
```

### log_odoo.sh

Показывает лог сервера.

**Использование:**
```bash
# Последние 50 строк (по умолчанию)
./log_odoo.sh

# Последние 100 строк
./log_odoo.sh 100

# Все строки
./log_odoo.sh 1000
```

## 💡 Полезные команды

### Проверить, запущен ли сервер:
```bash
ps aux | grep odoo-bin | grep -v grep
```

### Найти процесс на порту 8069:
```bash
lsof -i :8069
# или
netstat -tlnp | grep 8069
```

### Посмотреть все логи Odoo:
```bash
tail -f /tmp/tmc_request_odoo.log
```

### Убить все процессы Odoo принудительно:
```bash
pkill -9 -f odoo-bin
```

## 🔧 Автоматизация

### Добавить алиасы в ~/.bashrc или ~/.zshrc:

```bash
# Алиасы для Odoo
alias odoo-start='cd /path/to/tmc_request/scripts && ./start_odoo.sh'
alias odoo-stop='cd /path/to/tmc_request/scripts && ./stop_odoo.sh'
alias odoo-restart='cd /path/to/tmc_request/scripts && ./restart_odoo.sh'
alias odoo-status='cd /path/to/tmc_request/scripts && ./status_odoo.sh'
alias odoo-log='cd /path/to/tmc_request/scripts && ./log_odoo.sh'
```

После этого можно использовать:
```bash
source ~/.bashrc  # или перезапустите терминал

odoo-start    # запустить
odoo-stop     # остановить
odoo-status   # проверить статус
```

## 🐛 Решение проблем

### Сервер не запускается?

1. Проверьте лог: `./log_odoo.sh 100`
2. Убедитесь, что порт 8069 свободен: `lsof -i :8069`
3. Если порт занят — остановите процесс: `./stop_odoo.sh`

### Скрипт says "сервер запущен", но браузер не отвечает?

1. Проверьте статус: `./status_odoo.sh`
2. Посмотрите лог: `./log_odoo.sh`
3. Возможно, сервер ещё загружается — подождите 10-15 секунд

### "Permission denied" при запуске скрипта?

```bash
chmod +x *.sh
```

### Нужно остановить все процессы Odoo?

```bash
pkill -9 -f odoo-bin
# или
./stop_odoo.sh  # скрипт сам найдёт все процессы
```

## 📁 Структура логов

По умолчанию:
```
/tmp/
├── tmc_request_odoo.pid        # PID файл сервера
└── tmc_request_odoo.log        # Лог сервера
```

Пути можно изменить через переменные окружения `ODOO_PID` и `ODOO_LOG`.

## 🎯 Типичный workflow

```bash
# 1. Запустить сервер
./start_odoo.sh

# 2. Открыть браузер и протестировать

# 3. Изменить код модуля

# 4. Перезапустить сервер
./restart_odoo.sh

# 5. Проверить логи на ошибки
./log_odoo.sh 50

# 6. Остановить сервер когда работа закончена
./stop_odoo.sh
```

---

**Все скрипты готовы к использованию!** 🚀
