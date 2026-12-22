# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class TmcReturnWizard(models.TransientModel):
    _name = 'tmc.return.wizard'
    _description = 'Мастер возврата ТМЦ'

    request_id = fields.Many2one('tmc.request', 'Заявка', required=True)
    return_qty = fields.Float('Количество возврата', required=True)
    reason = fields.Text('Причина возврата', required=True)

    @api.onchange('request_id')
    def _onchange_request_id(self):
        if self.request_id:
            self.return_qty = self.request_id.issued_qty

    def action_return(self):
        """Создать возврат через reverse transfer"""
        self.ensure_one()
        request = self.request_id
        if not request.picking_id:
            raise UserError(_('Заявка не связана с накладной на выдачу.'))
        picking = request.picking_id
        move = picking.move_ids.filtered(lambda m: m.product_id == request.product_id)
        if not move:
            raise UserError(_('В накладной не найдена строка с этим товаром.'))
        # Создаём возвратный picking через reverse transfer
        reverse_vals = {
            'picking_type_id': picking.picking_type_id.return_picking_type_id.id or picking.picking_type_id.id,
            'origin': picking.name,
            'move_ids': [(0, 0, {
                'name': move.name,
                'product_id': move.product_id.id,
                'product_uom': move.product_uom.id,
                'product_uom_qty': self.return_qty,
                'location_id': move.location_dest_id.id,
                'location_dest_id': move.location_id.id,
                'origin_returned_move_id': move.id,
            })],
        }
        return_picking = self.env['stock.picking'].create(reverse_vals)
        return_picking.action_confirm()
        # Обновляем статус заявки
        request.write({
            'state': 'returned',
            'rejection_reason': self.reason,
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'stock.picking',
            'view_mode': 'form',
            'res_id': return_picking.id,
        }
