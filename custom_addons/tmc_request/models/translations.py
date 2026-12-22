# -*- coding: utf-8 -*-
"""
Переводы для стандартных моделей Odoo на русский язык
"""
from odoo import models, api, fields


class StockPickingTranslation(models.Model):
    _inherit = 'stock.picking'
    
    state = fields.Selection(
        selection_add=[
            ('draft', 'Черновик'),
            ('waiting', 'Ожидание'),
            ('confirmed', 'Подтверждено'),
            ('assigned', 'Назначено'),
            ('done', 'Выполнено'),
            ('cancel', 'Отменено'),
        ],
        string='Статус'
    )


class StockPickingTypeTranslation(models.Model):
    _inherit = 'stock.picking.type'
    
    name = fields.Char(
        string='Название типа операции',
        translate=True
    )


class PurchaseOrderTranslation(models.Model):
    _inherit = 'purchase.order'
    
    state = fields.Selection(
        selection_add=[
            ('draft', 'Черновик'),
            ('sent', 'Отправлено'),
            ('to approve', 'Ожидает подтверждения'),
            ('purchase', 'Заказ'),
            ('done', 'Завершено'),
            ('cancel', 'Отменено'),
        ],
        string='Статус'
    )


class StockMoveTranslation(models.Model):
    _inherit = 'stock.move'
    
    state = fields.Selection(
        selection_add=[
            ('draft', 'Черновик'),
            ('waiting', 'Ожидание'),
            ('confirmed', 'Подтверждено'),
            ('assigned', 'Назначено'),
            ('done', 'Выполнено'),
            ('cancel', 'Отменено'),
        ],
        string='Статус'
    )
