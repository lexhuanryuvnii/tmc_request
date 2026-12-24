# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class TmcRequestWizard(models.TransientModel):
    _name = 'tmc.request.wizard'
    _description = 'Мастер создания заявок на ТМЦ'

    daily_report_id = fields.Many2one('tmc.daily.report', 'Суточный рапорт', required=True)
    department_id = fields.Many2one('hr.department', 'Подразделение', required=True,
                                    help='Цех или бригада, для которой создаётся заявка')
    production_order_id = fields.Many2one('tmc.production.order', 'Производственный заказ')
    product_id = fields.Many2one('product.product', 'Номенклатура', required=True)
    product_uom_id = fields.Many2one('uom.uom', 'Единица измерения', required=True)
    quantity = fields.Float('Количество', required=True, digits='Product Unit of Measure')
    needed_by = fields.Date('Желаемый срок', required=True, default=lambda self: fields.Date.today() + fields.timedelta(days=1))
    notes = fields.Text('Примечания')

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.product_uom_id = self.product_id.uom_id
            if not self.product_id.purchase_ok:
                return {'warning': {
                    'title': _('Предупреждение'),
                    'message': _('Товар %(product)s не помечен как закупаемый.', product=self.product_id.display_name)
                }}

    def action_create(self):
        """Создать заявку"""
        self.ensure_one()
        request = self.env['tmc.request'].create({
            'daily_report_id': self.daily_report_id.id,
            'department_id': self.department_id.id,
            'production_order_id': self.production_order_id.id,
            'product_id': self.product_id.id,
            'product_uom_id': self.product_uom_id.id,
            'quantity': self.quantity,
            'needed_by': self.needed_by,
            'notes': self.notes,
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'tmc.request',
            'view_mode': 'form',
            'res_id': request.id,
        }
