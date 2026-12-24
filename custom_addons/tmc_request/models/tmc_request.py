# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class TmcRequest(models.Model):
    _name = 'tmc.request'
    _description = 'Заявка на ТМЦ (ЗМ)'
    _order = 'name desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char('Номер заявки', required=True, copy=False, default=lambda self: self.env['ir.sequence'].next_by_code('tmc.request') or '/')
    date = fields.Date('Дата заявки', required=True, default=fields.Date.today)
    daily_report_id = fields.Many2one('tmc.daily.report', 'Суточный рапорт')
    department_id = fields.Many2one('hr.department', 'Подразделение', required=True,
                                    help='Цех или бригада, для которой создана заявка')
    mrp_production_id = fields.Many2one('mrp.production', 'Производственный заказ',
                                        help='Связанный производственный заказ (МРЗ)')
    product_id = fields.Many2one('product.product', 'Номенклатура', required=True)
    product_uom_id = fields.Many2one('uom.uom', 'Единица измерения', required=True)
    quantity = fields.Float('Количество', required=True, digits='Product Unit of Measure')
    needed_by = fields.Date('Желаемый срок', help='T+1 по умолчанию')
    responsible_id = fields.Many2one('res.users', 'Ответственный', default=lambda self: self.env.user)
    notes = fields.Text('Примечания')
    state = fields.Selection([
        ('draft', 'На согласовании'),
        ('clarification', 'Уточняется'),
        ('approved', 'Принято к обеспечению'),
        ('to_purchase', 'Передано в закупку'),
        ('in_stock', 'Обеспечено со склада'),
        ('issued', 'Выдано'),
        ('issued_partial', 'Выдано частично'),
        ('closed', 'Закрыт'),
        ('returned', 'Возвращено'),
        ('rejected', 'Отклонено'),
    ], string='Статус', default='draft', required=True, tracking=True)
    rejection_reason = fields.Text('Причина отклонения / уточнения')
    purchase_request_id = fields.Many2one('tmc.purchase.request', 'Заявка на закупку')
    picking_id = fields.Many2one('stock.picking', 'Накладная на выдачу (РН)')
    issued_qty = fields.Float('Выдано', compute='_compute_issued_qty', store=True)
    accepted_qty = fields.Float('Принято в цехе', compute='_compute_accepted_qty', store=True)
    return_qty = fields.Float('Возврат', compute='_compute_return_qty', store=True)

    @api.depends('picking_id.move_ids.quantity')
    def _compute_issued_qty(self):
        for req in self:
            req.issued_qty = sum(req.picking_id.move_ids.filtered(lambda m: m.product_id == req.product_id).mapped('quantity'))

    @api.depends('picking_id.move_ids.quantity')
    def _compute_accepted_qty(self):
        # По определению: принято = выдано (нет отдельного движения при приёмке в цехе)
        self._compute_issued_qty()

    @api.depends('picking_id.return_ids.move_ids.quantity')
    def _compute_return_qty(self):
        for req in self:
            if req.picking_id:
                total_return = 0.0
                for ret_picking in req.picking_id.return_ids:
                    total_return += sum(ret_picking.move_ids.filtered(lambda m: m.product_id == req.product_id).mapped('quantity'))
                req.return_qty = total_return
            else:
                req.return_qty = 0.0

    def action_approve(self):
        """Принять заявку к обеспечению"""
        for req in self:
            if req.state != 'draft':
                raise UserError(_('Можно согласовать только заявку в статусе «На согласовании».'))
            req.state = 'approved'

    def action_clarify(self):
        """Вернуть на уточнение"""
        for req in self:
            if req.state not in ['draft', 'approved']:
                raise UserError(_('Заявку можно вернуть на уточнение только до передачи в закупку.'))
            if not req.rejection_reason:
                raise UserError(_('Укажите причину возврата на уточнение.'))
            req.state = 'clarification'

    def action_reject(self):
        """Отклонить заявку"""
        for req in self:
            if req.state not in ['draft', 'approved']:
                raise UserError(_('Заявку можно отклонить только до передачи в закупку.'))
            if not req.rejection_reason:
                raise UserError(_('Укажите причину отклонения.'))
            req.state = 'rejected'

    def action_to_purchase(self):
        """Передать в закупку — создаёт ЗК"""
        for req in self:
            if req.state != 'approved':
                raise UserError(_('Можно передать в закупку только согласованную заявку.'))
            purchase_request = self.env['tmc.purchase.request'].create({
                'product_id': req.product_id.id,
                'product_uom_id': req.product_uom_id.id,
                'quantity': req.quantity,
                'needed_by': req.needed_by,
                'department_id': req.department_id.id,
                'mrp_production_id': req.mrp_production_id.id,
                'request_ids': [(6, 0, req.ids)],
            })
            req.purchase_request_id = purchase_request.id
            req.state = 'to_purchase'
            purchase_request.action_confirm()

    def action_to_stock(self):
        """Обозначить как обеспеченную со склада"""
        for req in self:
            if req.state != 'approved':
                raise UserError(_('Можно перевести в статус «Обеспечено» только согласованную заявку.'))
            req.state = 'in_stock'

    def action_create_picking(self):
        """Создать РН на выдачу со склада подразделения.

        Использует локацию склада, привязанного к подразделению заявки.
        Если склад не привязан, используется локация по умолчанию (stock).
        """
        self.ensure_one()
        if self.state not in ['approved', 'in_stock']:
            raise UserError(_('Можно создать РН только для согласованной заявки или заявки, обеспеченной со склада.'))

        # Определяем локацию-источник: склад подразделения или основная локация
        if self.department_id.location_id:
            source_location = self.department_id.location_id.id
        else:
            source_location = self.env.ref('stock.stock_location_stock').id

        # Получаем picking type для выдачи со склада подразделения
        # Используем внутренний тип перемещения (internal) вместо customer delivery
        picking_type = self.env.ref('stock.picking_type_internal')

        picking = self.env['stock.picking'].create({
            'picking_type_id': picking_type.id,
            'location_id': source_location,
            'location_dest_id': source_location,  # Временное решение: из локации в себя
            'move_ids': [(0, 0, {
                'name': self.product_id.display_name,
                'product_id': self.product_id.id,
                'product_uom': self.product_uom_id.id,
                'product_uom_qty': self.quantity,
                'location_id': source_location,
                'location_dest_id': source_location,
            })],
        })
        picking.action_confirm()
        self.picking_id = picking.id
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'stock.picking',
            'view_mode': 'form',
            'res_id': picking.id,
        }

    def action_close(self):
        """Закрыть заявку"""
        for req in self:
            if req.state not in ['issued', 'issued_partial']:
                raise UserError(_('Можно закрыть только выданную или частично выданную заявку.'))
            req.state = 'closed'

    def action_return(self):
        """Открыть мастер возврата"""
        self.ensure_one()
        if not self.picking_id:
            raise UserError(_('Заявка не связана с накладной на выдачу.'))
        return {
            'name': _('Возврат ТМЦ'),
            'type': 'ir.actions.act_window',
            'res_model': 'tmc.return.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_request_id': self.id,
            },
        }
