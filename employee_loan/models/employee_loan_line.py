# -*- coding: utf-8 -*-
from odoo import fields, models


class EmployeeLoanLine(models.Model):
    _name = 'employee.loan.line'
    _description = 'Loan Repayment Line'
    _order = 'sequence'

    loan_id = fields.Many2one(
        'employee.loan', string='Loan', required=True, ondelete='cascade')

    sequence = fields.Integer(string='#', default=1)

    date = fields.Date(string='Due Date', required=True)

    amount = fields.Float(string='Amount', required=True)

    paid = fields.Boolean(string='Paid', default=False)

    paid_date = fields.Date(string='Paid Date')

    employee_id = fields.Many2one(
        related='loan_id.employee_id', store=True, string='Employee')

    def action_mark_paid(self):
        for line in self:
            line.paid = True
            line.paid_date = fields.Date.today()
            # Auto-close if fully paid
            if all(line.loan_id.loan_line_ids.mapped('paid')):
                line.loan_id.state = 'closed'

    def action_mark_unpaid(self):
        for line in self:
            line.paid = False
            line.paid_date = False
            if line.loan_id.state == 'closed':
                line.loan_id.state = 'approved'
