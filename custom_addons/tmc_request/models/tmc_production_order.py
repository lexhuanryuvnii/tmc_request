# -*- coding: utf-8 -*-
from odoo import api, fields, models


class TmcProductionOrder(models.Model):
    _name = 'tmc.production.order'
    _description = 'Производственный заказ (заказ ЗП)'
    _order = 'name desc'

    name = fields.Char('Номер заказа', required=True, copy=False, default=lambda self: self.env['ir.sequence'].next_by_code('tmc.production.order') or '/')
    department_id = fields.Many2one('hr.department', 'Подразделение', required=True,
                                    help='Цех или бригада, выполняющая заказ')
    product_id = fields.Many2one('product.product', 'Продукция')
    date_start = fields.Date('Дата начала')
    date_end = fields.Date('Дата окончания')
    state = fields.Selection([
        ('draft', 'Черновик'),
        ('confirmed', 'Активен'),
        ('done', 'Завершён'),
        ('cancelled', 'Отменён'),
    ], string='Статус', default='draft', required=True)
    notes = fields.Text('Примечания')
    report_ids = fields.One2many('tmc.daily.report', 'production_order_id', 'Суточные рапорты')
    request_ids = fields.One2many('tmc.request', 'production_order_id', 'Заявки на ТМЦ')

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_done(self):
        self.write({'state': 'done'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})
