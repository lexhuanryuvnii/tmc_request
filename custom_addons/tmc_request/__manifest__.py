# -*- coding: utf-8 -*-
{
    'name': 'Снабжение цеха: заявки на ТМЦ',
    'summary': 'Суточные рапорта, заявки на ТМЦ, закупки и выдача в цех',
    'description': """
Сквозной цикл обеспечения цеха:
суточный рапорт -> заявка на ТМЦ (ЗМ) -> заявка на закупку (ЗК) ->
группа закупок (ГР) -> ТКП -> заказ поставщику -> приёмка (ПР) -> выдача в цех (РН).
""",
    'version': '18.0.1.0.0',
    'category': 'Inventory',
    'author': 'Александр Сажин (ПИ-25М, СФТИ НИЯУ МИФИ)',
    'website': 'https://github.com/lexhuanryuvnii/tmc_request',
    'license': 'LGPL-3',
    'depends': ['base', 'mail', 'product', 'uom', 'stock', 'purchase'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/tmc_data.xml',
        'views/tmc_workshop_views.xml',
        'views/tmc_production_order_views.xml',
        'views/tmc_daily_report_views.xml',
        'views/tmc_request_views.xml',
        'views/tmc_purchase_request_views.xml',
        'views/tmc_purchase_group_views.xml',
        'views/tmc_vendor_offer_views.xml',
        'views/tmc_wizard_views.xml',
        'views/stock_picking_views.xml',
        'views/tmc_menus.xml',
    ],
    'demo': [
        'demo/tmc_demo.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
