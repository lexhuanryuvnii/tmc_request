# Инструкция по установке модуля "Снабжение цеха"

## 📋 Содержание

1. [Требования](#требования)
2. [Установка Odoo 18](#установка-odoo-18)
3. [Установка модуля](#установка-модуля)
4. [Настройка базы данных](#настройка-базы-данных)
5. [Проверка установки](#проверка-установки)
6. [Устранение проблем](#устранение-проблем)

---

## Требования

### Программное обеспечение

- **Odoo**: 18.0 (Community или Enterprise)
- **Python**: 3.11 или выше
- **PostgreSQL**: 12 или выше
- **ОС**: Linux, macOS или Windows

### Проверка версий

```bash
# Проверка Python
python3 --version  # должно быть 3.11+

# Проверка PostgreSQL
psql --version     # должно быть 12+

# Проверка Odoo
./odoo-bin --version  # должно быть 18.0
```

---

## Установка Odoo 18

### Вариант 1: Установка из исходников (рекомендуется для разработки)

```bash
# Клонируйте Odoo 18
git clone https://github.com/odoo/odoo.git --branch 18.0 --depth 1
cd odoo

# Создайте виртуальное окружение
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate     # Windows

# Установите зависимости
pip install -r requirements.txt
```

### Вариант 2: Использование Docker

```bash
# Запустите Odoo 18 через Docker
docker run -p 8069:8069 -e POSTGRES_USER=odoo -e POSTGRES_PASSWORD=odoo -e POSTGRES_DB=postgres --name odoo odoo:18.0
```

### Вариант 3: Готовые пакеты (Windows/macOS)

Скачайте установщик с [официального сайта Odoo](https://www.odoo.com/page/download).

---

## Установка модуля

### Шаг 1: Получение модуля

```bash
# Склонируйте репозиторий
git clone https://github.com/lexhuanryuvnii/tmc_request.git
cd tmc_request
```

### Шаг 2: Копирование в папку addons

**Способ A: Копирование в существующую установку Odoo**

```bash
# Скопируйте модуль в папку addons вашего Odoo
cp -r custom_addons/tmc_request /path/to/odoo/addons/

# Или создайте symlink (для разработки)
ln -s /path/to/tmc_request/custom_addons/tmc_request /path/to/odoo/addons/tmc_request
```

**Способ B: Добавление пути в конфигурацию**

Отредактируйте `odoo.conf`:

```ini
[options]
addons_path = /path/to/odoo/addons,/path/to/tmc_request/custom_addons
```

### Шаг 3: Перезапуск Odoo

```bash
# Остановите Odoo (если запущен)
# Ctrl+C в терминале

# Запустите снова
./odoo-bin -c odoo.conf
```

Или используйте скрипты:

```bash
cd /path/to/tmc_request/scripts
./start_odoo.sh
```

---

## Настройка базы данных

### Шаг 1: Создание базы данных

**Через интерфейс Odoo:**

1. Откройте http://localhost:8069
2. Следуйте инструкциям мастера настройки
3. Создайте новую базу данных
4. Запомните имя базы, логин и пароль администратора

**Через PostgreSQL:**

```bash
# Подключитесь к PostgreSQL
sudo -u postgres psql

# Создайте базу
CREATE DATABASE tmc_demo;

# Выйдите
\q
```

### Шаг 2: Установка модуля

**Через интерфейс Odoo:**

1. Войдите в Odoo как администратор
2. Перейдите: **Приложения** (Apps)
3. Уберите фильтр "Приложения" (оставьте только "Модули")
4. В поиске введите: **tmc_request** или **Снабжение цеха**
5. Нажмите **Установить**

**Через командную строку:**

```bash
./odoo-bin -c odoo.conf -d tmc_demo -i tmc_request --stop-after-init
```

### Шаг 3: Загрузка демо-данных

Демо-данные загружаются автоматически при установке, если:
- База данных создана с опцией "Demo data"
- При установке не указан флаг `--without_demo`

**Ручная загрузка демо-данных:**

```bash
./odoo-bin -c odoo.conf -d tmc_demo -u tmc_request --stop-after-init
```

---

## Проверка установки

### 1. Проверка модуля

1. Войдите в Odoo
2. Перейдите: **Приложения** → **Модули**
3. Найдите "Снабжение цеха: заявки на ТМЦ"
4. Статус должен быть "Установлено"

### 2. Проверка меню

В главном меню должно появиться:

- **Снабжение цеха** (новое меню)
  - Цеха
  - Бригады
  - Производственные заказы
  - Суточные рапорты
  - Заявки на ТМЦ
  - Заявки на закупку
  - Группы закупок
  - ТКП поставщиков

### 3. Проверка демо-данных

1. Перейдите: **Снабжение цеха** → **Цеха**
2. Должно быть 2 записи: "Механический цех" и "Сборочный цех"
3. Перейдите: **Снабжение цеха** → **Заявки на ТМЦ**
4. Должны быть записи в разных статусах

### 4. Создание тестовой заявки

1. **Снабжение цеха** → **Суточные рапорты** → **Создать**
2. Заполните поля:
   - Цех: выберите из списка
   - Дата: сегодняшняя дата
3. Добавьте строку в "Потребность в ТМЦ"
4. Сохраните
5. Нажмите "Создать заявку"
6. Проверьте, что заявка создана

Если все шаги выполнены успешно — модуль установлен правильно! ✅

---

## Устранение проблем

### Проблема: Модуль не отображается в списке

**Решение:**

1. Проверьте, что модуль скопирован в папку addons
2. Перезапустите Odoo
3. Обновите список модулей: **Приложения** → **Обновить список модулей**
4. Очистите кэш браузера (Ctrl+Shift+Delete)

### Проблема: Ошибка "Module not found"

**Решение:**

```bash
# Проверьте путь к модулю
ls -la /path/to/odoo/addons/tmc_request

# Если модуля нет — скопируйте
cp -r /path/to/tmc_request/custom_addons/tmc_request /path/to/odoo/addons/

# Перезапустите Odoo
./restart_odoo.sh
```

### Проблема: Демо-данные не загрузились

**Решение:**

```bash
# Обновите модуль с загрузкой демо
./odoo-bin -c odoo.conf -d tmc_demo -u tmc_request --stop-after-init

# Или загрузите вручную через shell
./odoo-bin shell -c odoo.conf -d tmc_demo
```

В shell выполните:
```python
# Загрузите демо-данные из Python файла
exec(open('/path/to/tmc_request/custom_addons/tmc_request/demo/tmc_demo.py').read())
env.cr.commit()
```

### Проблема: Ошибка прав доступа

**Решение:**

1. Убедитесь, что вошли как администратор
2. Проверьте настройки: **Настройки** → **Пользователи** → **Права доступа**
3. Убедитесь, что у вашей группы есть доступ к моделям `tmc.*`

### Проблема: Порт 8069 занят

**Решение:**

```bash
# Найдите процесс, занимающий порт
lsof -i :8069

# Остановите его
kill -9 PID

# Или измените порт в odoo.conf
http_port = 8070
```

### Проблема: Ошибка подключения к PostgreSQL

**Решение:**

```bash
# Проверьте, что PostgreSQL запущен
sudo systemctl status postgresql

# Запустите, если не запущен
sudo systemctl start postgresql

# Проверьте параметры в odoo.conf
db_host = localhost
db_port = 5432
db_user = odoo
db_password = odoo
```

---

## Additional Resources

- [Odoo Documentation](https://www.odoo.com/documentation/18.0/)
- [Odoo Development Guidelines](https://www.odoo.com/documentation/18.0/developer/reference/backend.html)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/12/)

---

**Готово!** Модуль установлен и готов к использованию.

Если возникли проблемы — проверьте логи Odoo: `tail -f /tmp/opencode/odoo_server.log`
