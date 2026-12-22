# -*- coding: utf-8 -*-
from odoo import api, fields, models


class StockPickingInherit(models.Model):
    _inherit = 'stock.picking'

    tmc_request_id = fields.Many2one('tmc.request', 'Заявка на ТМЦ')

    def button_validate(self):
        """Обновить статус заявки при проведении РН"""
        res = super(StockPickingInherit, self).button_validate()
        for picking in self:
            if picking.tmc_request_id and picking.state == 'done':
                request = picking.tmc_request_id
                if request.quantity > picking.move_ids.filtered(lambda m: m.product_id == request.product_id).mapped('quantity'):
                    request.state = 'issued_partial'
                else:
                    request.state = 'issued'
        return res
