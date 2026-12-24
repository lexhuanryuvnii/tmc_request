# -*- coding: utf-8 -*-
from odoo import api, fields, models


class HrDepartmentInherit(models.Model):
    """Расширение стандартного подразделения Odoo полями для модуля ТМЦ.

    Добавляет связь цеха/бригады со складом и локацией для приёмки ТМЦ.
    Это позволяет автоматически определять, куда поступают закупки
    для конкретного подразделения.
    """
    _inherit = 'hr.department'

    tmc_code = fields.Char(
        'Код ТМЦ',
        help='Краткий идентификатор подразделения (например, МЦ-2, КЦ-1)',
        copy=False
    )
    warehouse_id = fields.Many2one(
        'stock.warehouse',
        'Склад подразделения',
        help='Склад, на который поступают ТМЦ для этого подразделения',
        copy=False
    )
    location_id = fields.Many2one(
        'stock.location',
        'Локация хранения',
        domain="[('usage', '=', 'internal'), ('company_id', '=?', company_id)]",
        help='Внутренняя локация склада для хранения ТМЦ подразделения.\n'
             'Если не указана, используется основная локация склада.',
        copy=False
    )
    is_tmc_department = fields.Boolean(
        'Используется в ТМЦ',
        default=False,
        help='Признак использования подразделения в цикле снабжения ТМЦ'
    )
