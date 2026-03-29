"""
routes/tasks.py
Full CRUD for tasks: create, list, edit status, delete.
All routes are protected — login required.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import Task
from extensions import db
from datetime import datetime

tasks_bp = Blueprint('tasks', __name__, url_prefix='/tasks')


# ── List all tasks ─────────────────────────────────────────────────────────────
@tasks_bp.route('/')
@login_required
def index():
    filter_status   = request.args.get('status', 'all')
    filter_priority = request.args.get('priority', 'all')

    query = Task.query.filter_by(user_id=current_user.id)

    if filter_status != 'all':
        query = query.filter_by(status=filter_status)
    if filter_priority != 'all':
        query = query.filter_by(priority=filter_priority)

    tasks = query.order_by(Task.created_at.desc()).all()
    return render_template('tasks/index.html', tasks=tasks,
                           filter_status=filter_status,
                           filter_priority=filter_priority)


# ── Create task ────────────────────────────────────────────────────────────────
@tasks_bp.route('/create', methods=['POST'])
@login_required
def create():
    name     = request.form.get('name', '').strip()
    priority = request.form.get('priority', 'medium')
    due_date = request.form.get('due_date', '')

    if not name:
        flash('Task name is required.', 'error')
        return redirect(request.referrer or url_for('tasks.index'))

    task = Task(
        user_id  = current_user.id,
        name     = name,
        priority = priority,
        due_date = datetime.strptime(due_date, '%Y-%m-%d').date() if due_date else None,
    )
    db.session.add(task)
    db.session.commit()
    flash('Task added!', 'success')
    return redirect(request.referrer or url_for('tasks.index'))


# ── Update task (name / status / priority) ─────────────────────────────────────
@tasks_bp.route('/update/<int:task_id>', methods=['POST'])
@login_required
def update(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()

    task.name     = request.form.get('name', task.name).strip() or task.name
    task.status   = request.form.get('status',   task.status)
    task.priority = request.form.get('priority', task.priority)

    due_date_str = request.form.get('due_date', '')
    if due_date_str:
        task.due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()

    db.session.commit()
    flash('Task updated.', 'success')
    return redirect(request.referrer or url_for('tasks.index'))


# ── Toggle complete (AJAX) ─────────────────────────────────────────────────────
@tasks_bp.route('/toggle/<int:task_id>', methods=['POST'])
@login_required
def toggle(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    task.status = 'completed' if task.status != 'completed' else 'pending'
    db.session.commit()
    return jsonify({'status': task.status, 'task_id': task.id})


# ── Delete task ────────────────────────────────────────────────────────────────
@tasks_bp.route('/delete/<int:task_id>', methods=['POST'])
@login_required
def delete(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted.', 'info')
    return redirect(request.referrer or url_for('tasks.index'))


# ── API: get task JSON (for edit modal) ───────────────────────────────────────
@tasks_bp.route('/api/<int:task_id>')
@login_required
def api_get(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    return jsonify(task.to_dict())
