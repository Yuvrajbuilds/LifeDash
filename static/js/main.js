/**
 * main.js — Life Dashboard
 * Handles: sidebar toggle, dark mode, edit modals (tasks + expenses),
 *          AJAX task toggle (no full page reload)
 */

document.addEventListener('DOMContentLoaded', () => {

  // ── Sidebar mobile toggle ─────────────────────────────────────────────────
  const sidebar   = document.getElementById('sidebar');
  const hamburger = document.getElementById('hamburger');

  if (hamburger && sidebar) {
    hamburger.addEventListener('click', () => {
      sidebar.classList.toggle('open');
    });

    // Close sidebar when clicking outside on mobile
    document.addEventListener('click', (e) => {
      if (window.innerWidth <= 768 &&
          sidebar.classList.contains('open') &&
          !sidebar.contains(e.target) &&
          e.target !== hamburger) {
        sidebar.classList.remove('open');
      }
    });
  }

  // ── Dark mode toggle (AJAX — persists to DB) ──────────────────────────────
  const darkBtn = document.getElementById('darkModeBtn');
  const darkIcon = document.getElementById('darkIcon');

  if (darkBtn) {
    darkBtn.addEventListener('click', async () => {
      try {
        const res  = await fetch('/toggle-dark-mode', { method: 'POST' });
        const data = await res.json();

        document.documentElement.setAttribute(
          'data-theme', data.dark_mode ? 'dark' : 'light'
        );

        if (darkIcon) {
          darkIcon.textContent  = data.dark_mode ? '☀️' : '🌙';
          darkBtn.querySelector('span:last-child').textContent =
            data.dark_mode ? 'Light Mode' : 'Dark Mode';
        }
      } catch (err) {
        console.error('Dark mode toggle failed:', err);
      }
    });
  }

  // ── AJAX task toggle (check/uncheck without full reload) ─────────────────
  document.querySelectorAll('.toggle-form').forEach(form => {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const taskId = form.dataset.taskId;
      try {
        const res  = await fetch(form.action, { method: 'POST' });
        const data = await res.json();

        // Update UI on the tasks page
        const card = document.getElementById(`task-${taskId}`);
        if (card) {
          const isDone = data.status === 'completed';
          card.classList.toggle('task-done', isDone);

          const btn = card.querySelector('.check-btn');
          if (btn) {
            btn.textContent = isDone ? '✓' : '○';
            btn.classList.toggle('checked', isDone);
          }

          const namEl = card.querySelector('.task-name');
          if (namEl) namEl.style.textDecoration = isDone ? 'line-through' : '';

          // Update status badge
          const statusBadge = card.querySelector('[class*="badge-status-"]');
          if (statusBadge) {
            statusBadge.className = `badge badge-status-${data.status}`;
            statusBadge.textContent =
              data.status.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
          }
        }

        // Update UI on the dashboard recent-tasks list
        const dashItem = document.querySelector(`.recent-item .toggle-form[data-task-id="${taskId}"]`);
        if (dashItem) {
          const li  = dashItem.closest('.recent-item');
          const btn = dashItem.querySelector('.toggle-btn');
          if (li)  li.classList.toggle('done', data.status === 'completed');
          if (btn) btn.textContent = data.status === 'completed' ? '✓' : '○';
        }
      } catch (err) {
        console.error('Toggle failed:', err);
      }
    });
  });

  // ── Task edit modal ───────────────────────────────────────────────────────
  const taskModal       = document.getElementById('editTaskModal');
  const closeTaskModal  = document.getElementById('closeTaskModal');
  const cancelTaskModal = document.getElementById('cancelTaskModal');
  const editTaskForm    = document.getElementById('editTaskForm');

  document.querySelectorAll('.edit-task-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const id       = btn.dataset.id;
      const name     = btn.dataset.name;
      const status   = btn.dataset.status;
      const priority = btn.dataset.priority;
      const due      = btn.dataset.due;

      // Populate form fields
      document.getElementById('editTaskName').value     = name;
      document.getElementById('editTaskStatus').value   = status;
      document.getElementById('editTaskPriority').value = priority;
      document.getElementById('editTaskDue').value      = due;

      // Set form action to the update URL for this task
      editTaskForm.action = `/tasks/update/${id}`;

      taskModal.style.display = 'flex';
    });
  });

  const closeTaskFn = () => { if (taskModal) taskModal.style.display = 'none'; };
  if (closeTaskModal)  closeTaskModal.addEventListener('click', closeTaskFn);
  if (cancelTaskModal) cancelTaskModal.addEventListener('click', closeTaskFn);
  if (taskModal) taskModal.addEventListener('click', e => { if (e.target === taskModal) closeTaskFn(); });

  // ── Expense edit modal ────────────────────────────────────────────────────
  const expModal      = document.getElementById('editExpModal');
  const closeExpModal = document.getElementById('closeExpModal');
  const cancelExpModal= document.getElementById('cancelExpModal');
  const editExpForm   = document.getElementById('editExpForm');

  document.querySelectorAll('.edit-exp-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const id       = btn.dataset.id;
      const title    = btn.dataset.title;
      const amount   = btn.dataset.amount;
      const category = btn.dataset.category;
      const date     = btn.dataset.date;
      const note     = btn.dataset.note;

      document.getElementById('editExpTitle').value  = title;
      document.getElementById('editExpAmount').value = amount;
      document.getElementById('editExpDate').value   = date;
      document.getElementById('editExpNote').value   = note;

      const catSelect = document.getElementById('editExpCat');
      if (catSelect) {
        for (const opt of catSelect.options) {
          opt.selected = opt.value === category;
        }
      }

      editExpForm.action = `/expenses/update/${id}`;
      expModal.style.display = 'flex';
    });
  });

  const closeExpFn = () => { if (expModal) expModal.style.display = 'none'; };
  if (closeExpModal)  closeExpModal.addEventListener('click', closeExpFn);
  if (cancelExpModal) cancelExpModal.addEventListener('click', closeExpFn);
  if (expModal) expModal.addEventListener('click', e => { if (e.target === expModal) closeExpFn(); });

  // ── Auto-dismiss flash messages after 4 s ─────────────────────────────────
  document.querySelectorAll('.flash').forEach(flash => {
    setTimeout(() => {
      flash.style.transition = 'opacity .4s ease';
      flash.style.opacity = '0';
      setTimeout(() => flash.remove(), 400);
    }, 4000);
  });

  // ── Set today as default date for new expense inputs ──────────────────────
  document.querySelectorAll('input[type="date"]:not([value])').forEach(input => {
    if (!input.value) {
      input.value = new Date().toISOString().split('T')[0];
    }
  });

});
