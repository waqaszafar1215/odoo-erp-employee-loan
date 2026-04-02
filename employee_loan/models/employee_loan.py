# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError
from dateutil.relativedelta import relativedelta


class EmployeeLoan(models.Model):
    _name = 'employee.loan'
    _description = 'Employee Loan & Advance'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_request desc'

    name = fields.Char(
        string='Loan Reference', readonly=True,
        default='New', copy=False, tracking=True)

    employee_id = fields.Many2one(
        'hr.employee', string='Employee',
        required=True, tracking=True,
        states={'approved': [('readonly', True)], 'refused': [('readonly', True)]})

    department_id = fields.Many2one(
        'hr.department', string='Department',
        related='employee_id.department_id', store=True, readonly=True)

    loan_type = fields.Selection([
        ('loan',    'Loan'),
        ('advance', 'Salary Advance'),
    ], string='Type', required=True, default='loan', tracking=True)

    loan_amount = fields.Float(
        string='Loan Amount', required=True, tracking=True,
        states={'approved': [('readonly', True)]})

    installment = fields.Integer(
        string='No. of Installments', default=1, required=True,
        states={'approved': [('readonly', True)]})

    installment_amount = fields.Float(
        string='Installment Amount', compute='_compute_installment_amount', store=True)

    date_request = fields.Date(
        string='Request Date', default=fields.Date.today, required=True)

    date_start = fields.Date(
        string='Repayment Start', required=True,
        states={'approved': [('readonly', True)]})

    reason = fields.Text(string='Reason')

    state = fields.Selection([
        ('draft',    'Draft'),
        ('confirm',  'Confirmed'),
        ('approved', 'Approved'),
        ('refused',  'Refused'),
        ('closed',   'Closed'),
    ], string='Status', default='draft', tracking=True, copy=False)

    loan_line_ids = fields.One2many(
        'employee.loan.line', 'loan_id', string='Repayment Schedule')

    total_paid = fields.Float(
        string='Total Paid', compute='_compute_totals', store=True)

    balance = fields.Float(
        string='Balance', compute='_compute_totals', store=True)

    company_id = fields.Many2one(
        'res.company', string='Company', default=lambda self: self.env.company)

    currency_id = fields.Many2one(
        'res.currency', related='company_id.currency_id', readonly=True)

    # ── Computes ──────────────────────────────────────────────────────────

    @api.depends('loan_amount', 'installment')
    def _compute_installment_amount(self):
        for rec in self:
            if rec.installment > 0:
                rec.installment_amount = rec.loan_amount / rec.installment
            else:
                rec.installment_amount = rec.loan_amount

    @api.depends('loan_line_ids.paid')
    def _compute_totals(self):
        for rec in self:
            paid_lines = rec.loan_line_ids.filtered('paid')
            rec.total_paid = sum(paid_lines.mapped('amount'))
            rec.balance = rec.loan_amount - rec.total_paid

    # ── Onchanges ─────────────────────────────────────────────────────────

    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        if self.employee_id:
            self.department_id = self.employee_id.department_id

    # ── Actions ───────────────────────────────────────────────────────────

    def action_confirm(self):
        for rec in self:
            if rec.loan_amount <= 0:
                raise UserError(_('Loan amount must be greater than zero.'))
            if rec.installment <= 0:
                raise UserError(_('Number of installments must be at least 1.'))
            rec.state = 'confirm'

    def action_approve(self):
        for rec in self:
            if rec.name == 'New':
                rec.name = self.env['ir.sequence'].next_by_code('employee.loan') or 'New'
            rec._generate_repayment_schedule()
            rec.state = 'approved'
            rec.message_post(body=_('Loan approved and repayment schedule generated.'))

    def action_refuse(self):
        for rec in self:
            rec.state = 'refused'

    def action_reset_draft(self):
        for rec in self:
            rec.loan_line_ids.unlink()
            rec.state = 'draft'

    def action_close(self):
        for rec in self:
            if rec.balance > 0.01:
                raise UserError(_('Cannot close loan with outstanding balance of %.2f.') % rec.balance)
            rec.state = 'closed'

    # ── Repayment Schedule ────────────────────────────────────────────────

    def _generate_repayment_schedule(self):
        self.ensure_one()
        self.loan_line_ids.unlink()
        date = self.date_start
        lines = []
        for i in range(self.installment):
            lines.append({
                'loan_id':    self.id,
                'date':       date,
                'amount':     self.installment_amount,
                'sequence':   i + 1,
            })
            date = date + relativedelta(months=1)
        self.env['employee.loan.line'].create(lines)
