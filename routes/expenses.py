"""
routes/expenses.py
Full CRUD for expenses: create, list, edit, delete.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import Expense
from extensions import db
from datetime import datetime, date

expenses_bp = Blueprint('expenses', __name__, url_prefix='/expenses')

CATEGORIES = Expense.CATEGORIES


# ── List all expenses ──────────────────────────────────────────────────────────
@expenses_bp.route('/')
@login_required
def index():
    filter_cat = request.args.get('category', 'all')

    query = Expense.query.filter_by(user_id=current_user.id)
    if filter_cat != 'all':
        query = query.filter_by(category=filter_cat)

    expenses = query.order_by(Expense.date.desc()).all()
    total    = sum(e.amount for e in expenses)

    return render_template('expenses/index.html',
                           expenses=expenses,
                           total=round(total, 2),
                           categories=CATEGORIES,
                           filter_cat=filter_cat)


# ── Create expense ─────────────────────────────────────────────────────────────
@expenses_bp.route('/create', methods=['POST'])
@login_required
def create():
    title    = request.form.get('title', '').strip()
    amount   = request.form.get('amount', '')
    category = request.form.get('category', 'Other')
    exp_date = request.form.get('date', '')
    note     = request.form.get('note', '').strip()

    if not title or not amount:
        flash('Title and amount are required.', 'error')
        return redirect(request.referrer or url_for('expenses.index'))

    try:
        amount = round(float(amount), 2)
        if amount <= 0:
            raise ValueError
    except ValueError:
        flash('Amount must be a positive number.', 'error')
        return redirect(request.referrer or url_for('expenses.index'))

    expense = Expense(
        user_id  = current_user.id,
        title    = title,
        amount   = amount,
        category = category if category in CATEGORIES else 'Other',
        date     = datetime.strptime(exp_date, '%Y-%m-%d').date() if exp_date else date.today(),
        note     = note,
    )
    db.session.add(expense)
    db.session.commit()
    flash('Expense added!', 'success')
    return redirect(request.referrer or url_for('expenses.index'))


# ── Update expense ─────────────────────────────────────────────────────────────
@expenses_bp.route('/update/<int:exp_id>', methods=['POST'])
@login_required
def update(exp_id):
    expense = Expense.query.filter_by(id=exp_id, user_id=current_user.id).first_or_404()

    expense.title    = request.form.get('title', expense.title).strip() or expense.title
    expense.category = request.form.get('category', expense.category)
    expense.note     = request.form.get('note', expense.note or '').strip()

    try:
        amt = float(request.form.get('amount', expense.amount))
        if amt > 0:
            expense.amount = round(amt, 2)
    except ValueError:
        pass

    date_str = request.form.get('date', '')
    if date_str:
        expense.date = datetime.strptime(date_str, '%Y-%m-%d').date()

    db.session.commit()
    flash('Expense updated.', 'success')
    return redirect(request.referrer or url_for('expenses.index'))


# ── Delete expense ─────────────────────────────────────────────────────────────
@expenses_bp.route('/delete/<int:exp_id>', methods=['POST'])
@login_required
def delete(exp_id):
    expense = Expense.query.filter_by(id=exp_id, user_id=current_user.id).first_or_404()
    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted.', 'info')
    return redirect(request.referrer or url_for('expenses.index'))


# ── API: get expense JSON (for edit modal) ────────────────────────────────────
@expenses_bp.route('/api/<int:exp_id>')
@login_required
def api_get(exp_id):
    expense = Expense.query.filter_by(id=exp_id, user_id=current_user.id).first_or_404()
    return jsonify(expense.to_dict())
