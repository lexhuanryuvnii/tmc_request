# -*- coding: utf-8 -*-
"""
Правильные переводы для стандартных моделей Odoo на русский язык
Используем наследование views вместо Python translations
"""
from odoo import models, api, fields


class StockPickingViewTranslation(models.Model):
    """Перевод полей для приходных/расходных накладных"""
    _inherit = 'stock.picking'
    
    # Перевод названий полей через string attributes
    name = fields.Char(string='Номер документа')
    state = fields.Selection(string='Статус')
    origin = fields.Char(string='Основание')
    partner_id = fields.Many2one('res.partner', string='Контрагент')
    picking_type_id = fields.Many2one('stock.picking.type', string='Тип операции')
    location_id = fields.Many2one('stock.location', string='Со склада')
    location_dest_id = fields.Many2one('stock.location', string='На склад')
    scheduled_date = fields.Datetime(string='Запланированная дата')
    date_done = fields.Datetime(string='Дата выполнения')
    user_id = fields.Many2one('res.users', string='Ответственный')
    company_id = fields.Many2one('res.company', string='Компания')
    note = fields.Text(string='Примечания')
    backorder_ids = fields.One2many('stock.picking', 'backorder_of', string='Связанные накладные')
    move_ids = fields.One2many('stock.move', 'picking_id', string='Движения товара')


class StockPickingTypeTranslation(models.Model):
    """Перевод для типов операций"""
    _inherit = 'stock.picking.type'
    
    name = fields.Char(string='Название')
    code = fields.Selection(string='Код')
    sequence_id = fields.Many2one('ir.sequence', string='Последовательность')
    warehouse_id = fields.Many2one('stock.warehouse', string='Склад')
    default_location_src_id = fields.Many2one('stock.location', string='Склад-источник по умолчанию')
    default_location_dest_id = fields.Many2one('stock.location', string='Склад-назначение по умолчанию')


class PurchaseOrderTranslation(models.Model):
    """Перевод для заказов поставщикам"""
    _inherit = 'purchase.order'
    
    name = fields.Char(string='Номер заказа')
    state = fields.Selection(string='Статус')
    partner_id = fields.Many2one('res.partner', string='Поставщик')
    date_order = fields.Datetime(string='Дата заказа')
    date_planned = fields.Datetime(string='Плановая дата')
    company_id = fields.Many2one('res.company', string='Компания')
    user_id = fields.Many2one('res.users', string='Менеджер')
    currency_id = fields.Many2one('res.currency', string='Валюта')
    order_line = fields.One2many('purchase.order.line', 'order_id', string='Строки заказа')
    notes = fields.Text(string='Примечания')


class PurchaseOrderLineTranslation(models.Model):
    """Перевод для строк заказа"""
    _inherit = 'purchase.order.line'
    
    name = fields.Char(string='Описание')
    product_qty = fields.Float(string='Количество')
    price_unit = fields.Float(string='Цена за единицу')
    date_planned = fields.Datetime(string='Плановая дата')
    product_uom_id = fields.Many2one('uom.uom', string='Ед. изм.')


class StockMoveTranslation(models.Model):
    """Перевод для движений товара"""
    _inherit = 'stock.move'
    
    name = fields.Char(string='Наименование')
    state = fields.Selection(string='Статус')
    product_id = fields.Many2one('product.product', string='Продукт')
    product_uom_id = fields.Many2one('uom.uom', string='Ед. изм.')
    product_uom_qty = fields.Float(string='Плановое количество')
    quantity_done = fields.Float(string='Выполнено')
    date = fields.Datetime(string='Дата')
    date_expected = fields.Datetime(string='Ожидаемая дата')
    location_id = fields.Many2one('stock.location', string='Со склада')
    location_dest_id = fields.Many2one('stock.location', string='На склад')
    picking_id = fields.Many2one('stock.picking', string='Накладная')


class ProductTemplateTranslation(models.Model):
    """Перевод для товаров"""
    _inherit = 'product.template'
    
    name = fields.Char(string='Наименование')
    description = fields.Text(string='Описание')
    list_price = fields.Monetary(string='Цена продажи')
    standard_price = fields.Monetary(string='Себестоимость')
    uom_id = fields.Many2one('uom.uom', string='Ед. изм.')
    uom_po_id = fields.Many2one('uom.uom', string='Ед. изм. закупки')
    type = fields.Selection(string='Тип')
   categ_id = fields.Many2one('product.category', string='Категория')


class ResPartnerTranslation(models.Model):
    """Перевод для контрагентов"""
    _inherit = 'res.partner'
    
    name = fields.Char(string='Наименование')
    company_type = fields.Selection(string='Тип компании')
    email = fields.Char(string='Email')
    phone = fields.Char(string='Телефон')
    mobile = fields.Char(string='Мобильный')
    street = fields.Char(string='Улица')
    city = fields.Char(string='Город')
    zip = fields.Char(string='Индекс')
    country_id = fields.Many2one('res.country', string='Страна')
    category_id = fields.Many2many('res.partner.category', string='Категории')
