# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import api, fields, models


class TmcDemoLoader(models.Model):
    """Технический загрузчик демо-данных.

    Модель не представлена в интерфейсе (нет меню и прав доступа).
    Используется только XML-демо-данными модуля (demo/tmc_demo.xml)
    для создания документов, требующих проведения (stock picking с
    action_confirm/button_validate), которые нельзя описать чистым XML.

    В "боевой" базе данных модель не создаёт никаких записей и ни на что
    не влияет.
    """

    _name = 'tmc.demo.loader'
    _description = 'Загрузчик демо-данных ТМЦ'

    @api.model
    def load_demo_scenario(self):
        """Создаёт полный демо-сценарий: заказы, рапорты, заявки, закупки, ТКП."""
        dept_mehan = self.env.ref('tmc_request.hr_department_mehansbor')
        dept_kuzn = self.env.ref('tmc_request.hr_department_kuznichny')

        # --- Склады для подразделений ---
        # Создаём основные склады для каждого цеха
        warehouse_mehan = self.env['stock.warehouse'].create({
            'name': 'Склад МЦ-2',
            'code': 'WH2',
            'company_id': self.env.company.id,
        })
        warehouse_kuzn = self.env['stock.warehouse'].create({
            'name': 'Склад КЦ-1',
            'code': 'WH1',
            'company_id': self.env.company.id,
        })

        # Привязываем склады к подразделениям
        dept_mehan.write({
            'warehouse_id': warehouse_mehan.id,
            'location_id': warehouse_mehan.lot_stock_id.id,
        })
        dept_kuzn.write({
            'warehouse_id': warehouse_kuzn.id,
            'location_id': warehouse_kuzn.lot_stock_id.id,
        })

        products = {
            'cnmg': self.env.ref('tmc_request.product_cnmg'),
            'electrodes': self.env.ref('tmc_request.product_electrodes'),
            'sozh': self.env.ref('tmc_request.product_sozh'),
            'steel': self.env.ref('tmc_request.product_steel'),
            'fasteners': self.env.ref('tmc_request.product_fasteners'),
        }
        partners = {
            'metiz': self.env.ref('tmc_request.partner_metiz'),
            'stanko': self.env.ref('tmc_request.partner_stanko'),
        }

        today = fields.Date.context_today(self)
        stock_loc = self.env.ref('stock.stock_location_stock')

        # Остатки на складе не создаём: товары имеют тип "consu" (расходные материалы),
        # для которых в Odoo нет складских остатков (stock.quant).
        # Движения по складу создаются через stock.picking в демо-сценарии.

        # --- Производственные заказы (mrp.production) ---
        # Создаём простые BOM для демонстрации
        bom_electrodes = self.env['mrp.bom'].create({
            'product_tmpl_id': products['electrodes'].product_tmpl_id.id,
            'product_uom_id': products['electrodes'].uom_id.id,
            'product_qty': 1.0,
            'type': 'normal',
        })
        bom_sozh = self.env['mrp.bom'].create({
            'product_tmpl_id': products['sozh'].product_tmpl_id.id,
            'product_uom_id': products['sozh'].uom_id.id,
            'product_qty': 1.0,
            'type': 'normal',
        })

        po1 = self.env['mrp.production'].create({
            'product_id': products['electrodes'].id,
            'product_qty': 100.0,
            'product_uom_id': products['electrodes'].uom_id.id,
            'bom_id': bom_electrodes.id,
            'date_start': today - timedelta(days=30),
            'date_finished': today + timedelta(days=60),
            'state': 'confirmed',
        })
        po2 = self.env['mrp.production'].create({
            'product_id': products['sozh'].id,
            'product_qty': 50.0,
            'product_uom_id': products['sozh'].uom_id.id,
            'bom_id': bom_sozh.id,
            'date_start': today - timedelta(days=15),
            'date_finished': today + timedelta(days=45),
            'state': 'confirmed',
        })

        # --- Суточные рапорты ---
        report_047 = self.env['tmc.daily.report'].create({
            'name': 'СР-%s/047' % today.year,
            'date': today - timedelta(days=1),
            'department_id': dept_mehan.id,
            'mrp_production_id': po1.id,
            'output_value': 125000.0,
            'notes': 'Смена отработана штатно.',
            'state': 'accepted',
        })
        report_048 = self.env['tmc.daily.report'].create({
            'name': 'СР-%s/048' % today.year,
            'date': today,
            'department_id': dept_mehan.id,
            'mrp_production_id': po2.id,
            'output_value': 98000.0,
            'notes': 'Обнаружен расход электродов ниже нормы.',
            'state': 'draft',
        })

        # --- Заявки на ТМЦ в разных статусах ---
        zm_00142 = self.env['tmc.request'].create({
            'name': 'ЗМ-00142',
            'date': today,
            'daily_report_id': report_048.id,
            'department_id': dept_mehan.id,
            'mrp_production_id': po2.id,
            'product_id': products['electrodes'].id,
            'product_uom_id': products['electrodes'].uom_id.id,
            'quantity': 145.0,
            'needed_by': today + timedelta(days=1),
            'notes': 'Срочный дозаказ для внеплановой сварки.',
            'state': 'draft',
        })

        zm_00143 = self.env['tmc.request'].create({
            'name': 'ЗМ-00143',
            'date': today - timedelta(days=2),
            'daily_report_id': report_047.id,
            'department_id': dept_mehan.id,
            'mrp_production_id': po1.id,
            'product_id': products['cnmg'].id,
            'product_uom_id': products['cnmg'].uom_id.id,
            'quantity': 50.0,
            'needed_by': today + timedelta(days=3),
            'state': 'to_purchase',
        })

        zm_00144 = self.env['tmc.request'].create({
            'name': 'ЗМ-00144',
            'date': today - timedelta(days=3),
            'daily_report_id': report_047.id,
            'department_id': dept_mehan.id,
            'mrp_production_id': po1.id,
            'product_id': products['sozh'].id,
            'product_uom_id': products['sozh'].uom_id.id,
            'quantity': 30.0,
            'needed_by': today + timedelta(days=1),
            'state': 'in_stock',
        })

        # ЗМ-00145 — выдана со склада (полная выдача, РН проведена)
        picking_out = self.env['stock.picking'].create({
            'picking_type_id': self.env.ref('stock.picking_type_out').id,
            'location_id': stock_loc.id,
            'location_dest_id': self.env.ref('stock.stock_location_customers').id,
            'origin': 'Выдача в цех (ЗМ-00145)',
            'move_ids': [(0, 0, {
                'name': products['sozh'].name,
                'product_id': products['sozh'].id,
                'product_uom': products['sozh'].uom_id.id,
                'product_uom_qty': 30.0,
                'location_id': stock_loc.id,
                'location_dest_id': self.env.ref('stock.stock_location_customers').id,
            })],
        })
        picking_out.action_confirm()
        picking_out.button_validate()

        zm_00145 = self.env['tmc.request'].create({
            'name': 'ЗМ-00145',
            'date': today - timedelta(days=5),
            'daily_report_id': report_047.id,
            'department_id': dept_mehan.id,
            'mrp_production_id': po1.id,
            'product_id': products['sozh'].id,
            'product_uom_id': products['sozh'].uom_id.id,
            'quantity': 30.0,
            'needed_by': today - timedelta(days=2),
            'state': 'issued',
            'picking_id': picking_out.id,
        })

        # ЗМ-00146 — выдана частично (8 из 12 кг катанки)
        picking_partial = self.env['stock.picking'].create({
            'picking_type_id': self.env.ref('stock.picking_type_out').id,
            'location_id': stock_loc.id,
            'location_dest_id': self.env.ref('stock.stock_location_customers').id,
            'origin': 'Выдача в цех, частичная (ЗМ-00146)',
            'move_ids': [(0, 0, {
                'name': products['steel'].name,
                'product_id': products['steel'].id,
                'product_uom': products['steel'].uom_id.id,
                'product_uom_qty': 12.0,
                'location_id': stock_loc.id,
                'location_dest_id': self.env.ref('stock.stock_location_customers').id,
            })],
        })
        picking_partial.action_confirm()
        # Устанавливаем частичное количество (8 из 12 кг)
        picking_partial.move_ids._set_quantity_done(8.0)
        picking_partial.button_validate()

        zm_00146 = self.env['tmc.request'].create({
            'name': 'ЗМ-00146',
            'date': today - timedelta(days=4),
            'daily_report_id': report_047.id,
            'department_id': dept_mehan.id,
            'mrp_production_id': po1.id,
            'product_id': products['steel'].id,
            'product_uom_id': products['steel'].uom_id.id,
            'quantity': 12.0,
            'needed_by': today - timedelta(days=1),
            'state': 'issued_partial',
            'picking_id': picking_partial.id,
        })

        # ЗМ-00147 — отклонена
        zm_00147 = self.env['tmc.request'].create({
            'name': 'ЗМ-00147',
            'date': today - timedelta(days=6),
            'daily_report_id': report_047.id,
            'department_id': dept_mehan.id,
            'mrp_production_id': po1.id,
            'product_id': products['fasteners'].id,
            'product_uom_id': products['fasteners'].uom_id.id,
            'quantity': 500.0,
            'needed_by': today + timedelta(days=2),
            'state': 'rejected',
            'rejection_reason': 'Избыточное количество; на складе есть достаточный запас для ближайших задач.',
        })

        # --- Заявка на закупку и группа ---
        pr_00125 = self.env['tmc.purchase.request'].create({
            'name': 'ЗК-00125',
            'date': today - timedelta(days=1),
            'department_id': dept_mehan.id,
            'product_id': products['cnmg'].id,
            'product_uom_id': products['cnmg'].uom_id.id,
            'quantity': 50.0,
            'needed_by': today + timedelta(days=3),
            'request_ids': [(6, 0, zm_00143.ids)],
            'state': 'in_group',
        })

        group = self.env['tmc.purchase.group'].create({
            'name': 'ГР-00021',
            'date': today - timedelta(days=1),
            'product_id': products['cnmg'].id,
            'product_uom_id': products['cnmg'].uom_id.id,
            'purchase_request_ids': [(6, 0, pr_00125.ids)],
            'state': 'tqp_sent',
        })

        # --- ТКП поставщиков для группы ---
        self.env['tmc.vendor.offer'].create({
            'name': 'ТКП №1 — Метиз-Центр',
            'purchase_group_id': group.id,
            'partner_id': partners['metiz'].id,
            'price_unit': 4200.0,
            'arrival_date': today + timedelta(days=12),  # позднее срока needed_by
            'notes': 'Единственное предложение с наличием на складе.',
        })
        self.env['tmc.vendor.offer'].create({
            'name': 'ТКП №2 — Станкокомплект',
            'purchase_group_id': group.id,
            'partner_id': partners['stanko'].id,
            'price_unit': 4380.0,
            'arrival_date': today + timedelta(days=6),
            'notes': 'Более быстрый срок поставки.',
        })

        return True
