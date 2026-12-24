# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class TmcDailyReport(models.Model):
    _name = 'tmc.daily.report'
    _description = 'Суточный рапорт мастера участка'
    _order = 'date desc, name desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char('Номер рапорта', required=True, copy=False, default=lambda self: self.env['ir.sequence'].next_by_code('tmc.daily.report') or '/')
    date = fields.Date('Дата рапорта', required=True, default=fields.Date.today)
    department_id = fields.Many2one('hr.department', 'Подразделение', required=True,
                                    help='Цех или бригада, составившая рапорт')
    mrp_production_id = fields.Many2one('mrp.production', 'Производственный заказ',
                                        help='Связанный производственный заказ (МРЗ)')
    responsible_id = fields.Many2one('res.users', 'Ответственный мастер', default=lambda self: self.env.user)
    shift_hours = fields.Float('Часов в смене', default=8.0)
    output_value = fields.Float('Выполнено', help='Стоимость выполненной работы')
    notes = fields.Text('Примечания')
    state = fields.Selection([
        ('draft', 'Черновик'),
        ('formed', 'Сформирован'),
        ('accepted', 'Принят'),
    ], string='Статус', default='draft', required=True, tracking=True)
    request_ids = fields.One2many('tmc.request', 'daily_report_id', 'Заявки на ТМЦ')
    request_count = fields.Integer('Количество заявок', compute='_compute_request_count')

    @api.depends('request_ids')
    def _compute_request_count(self):
        for report in self:
            report.request_count = len(report.request_ids)

    def action_form(self):
        """Перевод в статус 'Сформирован' — можно создавать заявки"""
        for report in self:
            if report.state != 'draft':
                raise UserError(_('Можно сформировать только черновик.'))
            report.state = 'formed'

    def action_accept(self):
        """Перевод в статус 'Принят' — рапорт закрыт"""
        for report in self:
            if report.state != 'formed':
                raise UserError(_('Можно принять только сформированный рапорт.'))
            report.state = 'accepted'

    def action_create_requests(self):
        """Открыть мастер создания заявок"""
        self.ensure_one()
        if self.state == 'draft':
            raise UserError(_('Сначала сформируйте рапорт.'))
        return {
            'name': _('Создание заявок на ТМЦ'),
            'type': 'ir.actions.act_window',
            'res_model': 'tmc.request.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_daily_report_id': self.id,
                'default_department_id': self.department_id.id,
                'default_mrp_production_id': self.mrp_production_id.id,
            },
        }
