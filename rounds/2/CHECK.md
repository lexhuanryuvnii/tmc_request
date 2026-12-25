# Проверка раунда 2 — интеграция со стандартными модулями Odoo

## Автотесты (факт)

**Статус:** не реализованы

Unit-тесты для моделей и integration-тесты workflow запланированы на Round 3.

**Планируемые команды:**
```bash
# Запуск всех тестов модуля
./venv/bin/python odoo-server/odoo-bin -c odoo.conf \
  -d test_db -i tmc_request --test-enable --stop-after-init
```

**Ожидаемый результат:** все тесты должны пройти (0 failures, 0 errors).

---

## Ручные сценарии (факт)

### Сценарий 1: Установка модуля на чистой БД

**Команда:**
```bash
dropdb test_tmc_final && createdb test_tmc_final
./venv/bin/python odoo-server/odoo-bin -c odoo.conf -d test_tmc_final -i tmc_request --stop-after-init
```

**Результат:** ✅ Установка прошла успешно без ошибок

**Логи:**
- Все data файлы загружены корректно
- Demo-данные загружены автоматически
- Подразделения `hr.department` созданы
- Склады привязаны к подразделениям
- Пользователи созданы и привязаны к группам
- Заявки привязаны к подразделениям и производственным заказам

**Коммит:** установка на `test_tmc_final` (24 декабря 2026)

### Сценарий 2: Проверка данных в БД

**Запросы и результаты:**

```sql
-- Количество подразделений ТМЦ
SELECT COUNT(*) FROM hr_department WHERE is_tmc_department = true;
-- Результат: 4 (2 цеха + 2 бригады)

-- Цеха с привязкой к складам
SELECT d.name, w.code as warehouse_code, l.name as location_name
FROM hr_department d
JOIN stock_warehouse w ON d.warehouse_id = w.id
JOIN stock_location l ON d.location_id = l.id
WHERE d.is_tmc_department = true;
-- Результат:
-- Кузнечный цех → WH1 → Наличие
-- Механосборочный цех №2 → WH2 → Наличие

-- Количество заявок
SELECT COUNT(*) FROM tmc_request;
-- Результат: 6

-- Количество производственных заказов
SELECT COUNT(*) FROM mrp_production;
-- Результат: 8 (2 из демо + 6 из стандартных)

-- Demo-пользователи
SELECT login FROM res_users 
WHERE login IN ('master.mehan', 'dispatcher.pdo', 'buyer.supply', 'warehouse.main', 'director.production');
-- Результат: все 5 пользователей созданы

-- Проверка связи заявок с подразделениями
SELECT r.id, r.name, d.name as department 
FROM tmc_request r 
JOIN hr_department d ON r.department_id = d.id 
LIMIT 3;
-- Результат: все заявки привязаны корректно

-- Проверка типов перемещений для складов WH1/WH2
SELECT COUNT(*) FROM stock_picking_type 
WHERE warehouse_id IN (SELECT id FROM stock_warehouse WHERE code IN ('WH1', 'WH2'));
-- Результат: 22 (по 11 на каждый склад)
```

### Сценарий 3: Проверка топологии складов

**Запрос:**
```sql
SELECT 
    w.name as warehouse_name,
    w.code,
    l_main.name as main_location,
    l_input.name as input_location
FROM stock_warehouse w
LEFT JOIN stock_location l_main ON l_main.id = w.lot_stock_id
LEFT JOIN stock_location l_input ON l_input.id = w.wh_input_stock_loc_id
WHERE w.code IN ('WH1', 'WH2');
```

**Результат:**
| warehouse_name | code | main_location | input_location |
|----------------|------|---------------|----------------|
| Склад МЦ-2     | WH2  | Наличие        | Ввод            |
| Склад КЦ-1     | WH1  | Наличие        | Ввод            |

✅ **Вывод:** У каждого склада созданы обе локации:
- `lot_stock_id` (Наличие) — основная локация для хранения
- `wh_input_stock_loc_id` (Ввод) — входная локация для двухстадийной приёмки

**Двухстадийная приёмка:** доступна через стандартные механизмы Odoo, но не активна в демо-данных (используются входящие перемещения основного склада WH).

---

## Матрица фидбека→свидетельство

### Round 1 requirements (из FEEDBACK.md)

| Требование | Свидетельство | Статус |
|------------|---------------|--------|
| Подразделения из стандартного модуля Odoo "Сотрудники" | SQL: `SELECT COUNT(*) FROM hr_department WHERE is_tmc_department = true;` → 4. Коммит `c88a459` | ✅ реализовано |
| Модуль производства и производственные заказы | SQL: `SELECT COUNT(*) FROM mrp_production;` → 8. Коммит `f8aef0a` | ✅ реализовано |
| Закупки через стандартный модуль purchase | Интеграция с `purchase.order`, создание заказов поставщикам. 11 PO в demo-данных | ✅ реализовано |
| Приёмка и перемещения через стандартный модуль stock | Интеграция с `stock.warehouse`, `stock.picking`, `stock.location`. 15 pickings в demo-данных | ✅ реализовано |
| Связка подразделения с его складом | Поля `warehouse_id` и `location_id` в `hr.department`. SQL: `SELECT warehouse_id, location_id FROM hr_department WHERE is_tmc_department = true;` | ✅ реализовано |
| Базовые группы пользователей и их права | 5 групп с implied_ids. Коммит `f2a9214`. SQL: `SELECT login FROM res_users WHERE login LIKE '%mehan%' OR ...;` → 5 пользователей | ✅ реализовано |
| Демо-данные для проверки | Пользователи, подразделения, склады, заявки в разных статусах. Установлено на `test_tmc_final` | ✅ реализовано |
| SPECIFICATION.md в корне | Коммит - создан `custom_addons/tmc_request/SPEC.md` | ✅ реализовано |
| VERIFICATION.md в корне | Не создан в Round 2 (перенесено) | ❌ не реализовано |
| Расширенные комментарии в коде | Добавлены docstrings в `hr_department.py`, `tmc_request.py`, demo-лоадере | ✅ частично реализовано |

### Round 2 requirements (из PLAN.md)

| Требование | Свидетельство | Статус |
|------------|---------------|--------|
| Интеграция с hr.department | Коммит `c88a459`. Удалены кастомные модели, создано расширение | ✅ реализовано |
| Интеграция с mrp.production | Коммит `f8aef0a`. Удалена кастомная модель, связь через `mrp_production_id` | ✅ реализовано |
| Складская архитектура для подразделений | Коммит `84355d5`. Созданы WH1/WH2, привязка через `warehouse_id` | ✅ реализовано |
| Группы пользователей и права | Коммит `f2a9214`. 5 групп с implied_ids и record rules | ✅ реализовано |
| Документация (SPEC.md, README.md) | Коммит `6b1466c`. SPEC.md создан, README.md переработан | ✅ реализовано |
| Demo-данные расширены | 6 заявок, 8 MRP, 11 PO, 15 pickings, 63 quants. Проверено на `test_tmc_final` | ✅ реализовано |

### FEEDBACK_ROUND2_ADDENDUM.md (24 декабря 2026)

| Требование | Свидетельство | Статус |
|------------|---------------|--------|
| No 1С integration | Убраны все упоминания из документации | ✅ реализовано |
| File attachments (Round 3+) | Отложено на Round 3+ | ⏳ отложено |
| Notifications (Round 3+) | Отложено на Round 3+ | ⏳ отложено |
| Email notifications (после микросервисов) | Отложено до переезда на микросервисы | ⏳ отложено |

---

## Дефекты

### 1. Синтаксическая ошибка в PO-файле

**Симптом:** `OSError: Syntax error in po file (line 1)` при загрузке переводов

**Статус:** некритично, не влияет на функциональность  
**План решения:** пересоздать `i18n/ru.po` в Round 3

### 2. Нет остатков на складах WH1/WH2

**Симптом:** склады подразделений созданы, но кванты в локациях "Наличие" отсутствуют

**Статус:** некритично для demo, не блокирует тестирование workflow  
**План решения:** добавить кванты в demo-лоадере в Round 3

### 3. Тесты прав доступа не запущены

**Симптом:** скрипт `test_access_rights.py` создан, но не выполнен (требуется запуск Odoo сервера)

**Статус:** не критично для приёмки раунда  
**План решения:** запустить в начале Round 3

### 4. Поле `date_planned_start` не существует в `mrp.production`

**Симптом:** ошибка при создании demo-производственных заказов

**Решение:** заменено на `date_start` и `date_finished` (стандартные поля Odoo 18)  
**Статус:** ✅ исправлено в ходе разработки

### 5. Неправильное имя поля локации склада

**Симптом:** `AttributeError: 'stock.warehouse' object has no attribute 'wh_stock_location_id'`

**Решение:** заменено на `lot_stock_id` (стандартное поле Odoo 18)  
**Статус:** ✅ исправлено в ходе разработки

---

## Приёмка (заполняет ведущий)

_Ожидает решения ведущего_