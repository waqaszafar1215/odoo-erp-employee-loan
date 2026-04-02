# -*- coding: utf-8 -*-
{
    'name': 'Employee Loan & Advance',
    'version': '1.0.0',
    'category': 'Human Resources',
    'summary': 'Manage employee loans and salary advances with repayment schedules',
    'description': """
Employee Loan & Advance Management
====================================
- Apply for loans and salary advances
- Approve / Refuse workflow
- Auto repayment schedule generation
- Deduct installments from payslip
- Loan balance tracking
- Full history per employee
    """,
    'author': 'Odoo Circle',
    'website': 'https://odoocircle.com',
    'license': 'OPL-1',
    'depends': ['base', 'hr', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/loan_sequence.xml',
        'views/employee_loan_views.xml',
        'views/employee_loan_menu.xml',
        'views/res_partner_views.xml',
    ],
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': False,
    'auto_install': False,
    'price': 29.00,
    'currency': 'USD',
}
