"""
routes/dashboard.py
Main dashboard — aggregates summary data for the logged-in user.
"""

from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Task, Expense
from extensions import db
from sqlalchemy import func
from datetime import date, timedelta

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard')
@login_required
def index():
    uid = current_user.id

    # ── Task stats ──────────────────────────────────────────────────────────
    total_tasks     = Task.query.filter_by(user_id=uid).count()
    completed_tasks = Task.query.filter_by(user_id=uid, status='completed').count()
    pending_tasks   = Task.query.filter_by(user_id=uid, status='pending').count()
    in_progress     = Task.query.filter_by(user_id=uid, status='in_progress').count()

    recent_tasks = (Task.query
                    .filter_by(user_id=uid)
                    .order_by(Task.created_at.desc())
                    .limit(5).all())

    # ── Expense stats ───────────────────────────────────────────────────────
    total_expenses = (db.session.query(func.sum(Expense.amount))
                      .filter(Expense.user_id == uid)
                      .scalar() or 0)

    today       = date.today()
    month_start = today.replace(day=1)
    month_expenses = (db.session.query(func.sum(Expense.amount))
                      .filter(Expense.user_id == uid, Expense.date >= month_start)
                      .scalar() or 0)

    # Category breakdown for pie chart
    cat_rows = (db.session.query(Expense.category, func.sum(Expense.amount).label('total'))
                .filter(Expense.user_id == uid)
                .group_by(Expense.category)
                .all())
    categories  = [r.category for r in cat_rows]
    cat_amounts = [round(r.total, 2) for r in cat_rows]

    # Monthly bar chart — last 6 months
    monthly_labels  = []
    monthly_amounts = []
    for i in range(5, -1, -1):
        m_date = (today.replace(day=1) - timedelta(days=i * 28)).replace(day=1)
        if m_date.month == 12:
            m_end = m_date.replace(year=m_date.year + 1, month=1, day=1)
        else:
            m_end = m_date.replace(month=m_date.month + 1, day=1)

        m_total = (db.session.query(func.sum(Expense.amount))
                   .filter(Expense.user_id == uid,
                           Expense.date >= m_date,
                           Expense.date < m_end)
                   .scalar() or 0)

        monthly_labels.append(m_date.strftime('%b %Y'))
        monthly_amounts.append(round(m_total, 2))

    recent_expenses = (Expense.query
                       .filter_by(user_id=uid)
                       .order_by(Expense.date.desc())
                       .limit(5).all())

    return render_template('dashboard/index.html',
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        in_progress=in_progress,
        recent_tasks=recent_tasks,
        total_expenses=round(total_expenses, 2),
        month_expenses=round(month_expenses, 2),
        recent_expenses=recent_expenses,
        categories=categories,
        cat_amounts=cat_amounts,
        monthly_labels=monthly_labels,
        monthly_amounts=monthly_amounts,
    )
