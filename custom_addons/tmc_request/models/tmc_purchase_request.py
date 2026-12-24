# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class TmcPurchaseRequest(models.Model):
    _name = 'tmc.purchase.request'
    _description = 'Заявка на закупку (ЗК)'
    _order = 'name desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char('Номер заявки', required=True, copy=False, default=lambda self: self.env['ir.sequence'].next_by_code('tmc.purchase.request') or '/')
    date = fields.Date('Дата заявки', required=True, default=fields.Date.today)
    department_id = fields.Many2one('hr.department', 'Подразделение', required=True,
                                    help='Цех или бригада, инициировавшая закупку')
    mrp_production_id = fields.Many2one('mrp.production', 'Производственный заказ',
                                        help='Связанный производственный заказ (МРЗ)')
    product_id = fields.Many2one('product.product', 'Номенклатура', required=True)
    product_uom_id = fields.Many2one('uom.uom', 'Единица измерения', required=True)
    quantity = fields.Float('Количество', required=True, digits='Product Unit of Measure')
    needed_by = fields.Date('Желаемый срок')
    state = fields.Selection([
        ('new', 'Новая'),
        ('in_group', 'В группе'),
        ('ordered', 'Заказ оформлен'),
        ('cancelled', 'Отменена'),
    ], string='Статус', default='new', required=True, tracking=True)
    request_ids = fields.Many2many('tmc.request', 'tmc_purchase_request_tmc_request_rel', 'purchase_request_id', 'request_id', 'Заявки на ТМЦ')
    purchase_group_id = fields.Many2one('tmc.purchase.group', 'Группа закупок')

    def action_confirm(self):
        """Подтвердить заявку и попытаться объединить в группу"""
        for pr in self:
            if pr.state != 'new':
                raise UserError(_('Можно подтвердить только новую заявку.'))
            pr._try_merge_to_group()
            if pr.purchase_group_id:
                pr.state = 'in_group'

    def _try_merge_to_group(self):
        """Попытаться объединить с существующей группой (тот же продукт + UoM + дата ±3 дня)"""
        self.ensure_one()
        # Ищем группу с таким же продуктом, UoM и близкой датой
        group = self.env['tmc.purchase.group'].search([
            ('product_id', '=', self.product_id.id),
            ('product_uom_id', '=', self.product_uom_id.id),
            ('date', '>=', self.date - fields.Date.from_string(self.date).replace(day=1) + fields.timedelta(days=-3)),
            ('date', '<=', self.date + fields.Date.from_string(self.date).replace(day=1) + fields.timedelta(days=3)),
        ], limit=1)
        if group:
            self.purchase_group_id = group.id
            group.purchase_request_ids |= self
        else:
            # Создаём новую группу
            group = self.env['tmc.purchase.group'].create({
                'product_id': self.product_id.id,
                'product_uom_id': self.product_uom_id.id,
                'date': self.date,
                'purchase_request_ids': [(6, 0, self.ids)],
            })
            self.purchase_group_id = group.id

    def action_cancel(self):
        """Отменить заявку"""
        for pr in self:
            if pr.state in ['ordered']:
                raise UserError(_('Нельзя отменить заявку с оформленным заказом.'))
            pr.state = 'cancelled'
