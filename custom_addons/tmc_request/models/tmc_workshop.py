# -*- coding: utf-8 -*-
from odoo import api, fields, models


class TmcWorkshop(models.Model):
    _name = 'tmc.workshop'
    _description = 'Цех (машиностроительное производство)'
    _order = 'name'

    name = fields.Char('Наименование цеха', required=True)
    code = fields.Char('Код', help='Краткий идентификатор цеха (например, МЦ-2)')
    responsible_id = fields.Many2one('res.users', 'Ответственный мастер')
    brigade_ids = fields.One2many('tmc.brigade', 'workshop_id', 'Бригады')
    active = fields.Boolean('Активен', default=True)

    _sql_constraints = [
        ('name_uniq', 'unique(name)', 'Цех с таким наименованием уже существует.'),
    ]


class TmcBrigade(models.Model):
    _name = 'tmc.brigade'
    _description = 'Бригада цеха'
    _order = 'name'

    name = fields.Char('Наименование бригады', required=True)
    workshop_id = fields.Many2one('tmc.workshop', 'Цех', required=True, ondelete='cascade')
    leader_id = fields.Many2one('res.users', 'Бригадир')
    member_ids = fields.Many2many('res.users', 'tmc_brigade_member_rel', 'brigade_id', 'user_id', 'Члены бригады')
    active = fields.Boolean('Активна', default=True)
