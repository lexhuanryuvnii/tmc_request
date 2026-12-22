# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError
from datetime import timedelta


class TmcPurchaseGroup(models.Model):
    _name = 'tmc.purchase.group'
    _description = 'Группа закупок (ГР)'
    _order = 'name desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char('Номер группы', required=True, copy=False, default=lambda self: self.env['ir.sequence'].next_by_code('tmc.purchase.group') or '/')
    date = fields.Date('Дата формирования', required=True, default=fields.Date.today)
    product_id = fields.Many2one('product.product', 'Номенклатура', required=True)
    product_uom_id = fields.Many2one('uom.uom', 'Единица измерения', required=True)
    total_quantity = fields.Float('Общее количество', compute='_compute_total_quantity', store=True)
    state = fields.Selection([
        ('merged', 'Объединена'),
        ('tqp_sent', 'Запрос ТКП отправлен'),
        ('approving', 'На утверждении'),
        ('ordered', 'Заказ оформлен'),
        ('rejected', 'Отклонена'),
    ], string='Статус', default='merged', required=True, tracking=True)
    purchase_request_ids = fields.One2many('tmc.purchase.request', 'purchase_group_id', 'Заявки на закупку')
    vendor_offer_ids = fields.One2many('tmc.vendor.offer', 'purchase_group_id', 'ТКП (коммерческие предложения)')
    selected_offer_id = fields.Many2one('tmc.vendor.offer', 'Выбранное ТКП')
    purchase_order_id = fields.Many2one('purchase.order', 'Заказ поставщику')

    @api.depends('purchase_request_ids.quantity')
    def _compute_total_quantity(self):
        for group in self:
            group.total_quantity = sum(group.purchase_request_ids.mapped('quantity'))

    def action_send_tqp(self):
        """Отметить, что запрос ТКП отправлен"""
        for group in self:
            if group.state != 'merged':
                raise UserError(_('Запрос ТКП можно отправить только для объединённой группы.'))
            group.state = 'tqp_sent'

    def action_to_approving(self):
        """Перевести на утверждение"""
        for group in self:
            if group.state != 'tqp_sent':
                raise UserError(_('Перевод на утверждение возможен только после отправки запроса ТКП.'))
            if not group.vendor_offer_ids:
                raise UserError(_('Добавьте хотя бы одно ТКП.'))
            group.state = 'approving'

    def action_approve(self):
        """Утвердить заказ — создаёт заказ поставщику"""
        for group in self:
            if group.state != 'approving':
                raise UserError(_('Можно утвердить только группу на утверждении.'))
            if not group.selected_offer_id:
                raise UserError(_('Выберите ТКП для оформления заказа.'))
            # Проверяем, что выбранное ТКП не позднее срока
            offer = group.selected_offer_id
            latest_date = max(group.purchase_request_ids.mapped('needed_by'))
            if offer.arrival_date and offer.arrival_date > latest_date:
                raise UserError(_('Нельзя выбрать ТКП с датой поступления позже желаемого срока.'))
            # Создаём заказ поставщику
            po = self.env['purchase.order'].create({
                'partner_id': offer.partner_id.id,
                'date_order': fields.Date.today(),
                'order_line': [(0, 0, {
                    'name': group.product_id.display_name,
                    'product_id': group.product_id.id,
                    'product_qty': group.total_quantity,
                    'price_unit': offer.price_unit,
                    'product_uom': group.product_uom_id.id,
                    'date_planned': offer.arrival_date,
                })],
            })
            po.button_confirm()
            group.purchase_order_id = po.id
            group.state = 'ordered'
            # Обновляем заявки на закупку
            group.purchase_request_ids.write({'state': 'ordered'})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.order',
            'view_mode': 'form',
            'res_id': group.purchase_order_id.id,
        }

    def action_reject(self):
        """Отклонить группу"""
        for group in self:
            if group.state not in ['merged', 'tqp_sent', 'approving']:
                raise UserError(_('Можно отклонить группу только до оформления заказа.'))
            group.state = 'rejected'
