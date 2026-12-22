# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class TmcVendorOffer(models.Model):
    _name = 'tmc.vendor.offer'
    _description = 'ТКП (коммерческое предложение поставщика)'
    _order = 'price_unit'

    name = fields.Char('Наименование', required=True)
    purchase_group_id = fields.Many2one('tmc.purchase.group', 'Группа закупок', required=True, ondelete='cascade')
    partner_id = fields.Many2one('res.partner', 'Поставщик', required=True)
    price_unit = fields.Float('Цена за единицу', required=True, digits='Product Price')
    arrival_date = fields.Date('Дата поступления', required=True)
    notes = fields.Text('Примечания')
    is_late = fields.Boolean('Позднее срока', compute='_compute_is_late')
    is_selected = fields.Boolean('Выбрано', compute='_compute_is_selected')

    @api.depends('arrival_date', 'purchase_group_id.purchase_request_ids.needed_by')
    def _compute_is_late(self):
        for offer in self:
            if offer.purchase_group_id and offer.arrival_date:
                latest_date = max(offer.purchase_group_id.purchase_request_ids.mapped('needed_by'))
                offer.is_late = offer.arrival_date > latest_date
            else:
                offer.is_late = False

    @api.depends('purchase_group_id.selected_offer_id')
    def _compute_is_selected(self):
        for offer in self:
            offer.is_selected = offer.purchase_group_id.selected_offer_id.id == offer.id
