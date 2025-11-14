"""
Flask Web Application for To-Do App
===================================

This module provides a web interface for the To-Do application using Flask.
"""

from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from todo import TodoApp

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'

# Initialize TodoApp instance
todo_app = None

def get_todo_app():
    """Get or create TodoApp instance."""
    global todo_app
    if todo_app is None:
        try:
            todo_app = TodoApp()
        except Exception as e:
            flash(f'Database connection error: {e}', 'error')
            return None
    return todo_app


@app.route('/')
def index():
    """Display the home page with all tasks."""
    app_instance = get_todo_app()
    if not app_instance:
        return render_template('error.html', message='Failed to connect to database')

    try:
        # Get next task
        next_task = app_instance.next()

        # Get today's tasks
        today_tasks = app_instance.today()

        # Get tomorrow's tasks
        tomorrow_tasks = app_instance.tomorrow()

        return render_template('index.html',
                             next_task=next_task,
                             today_tasks=today_tasks,
                             tomorrow_tasks=tomorrow_tasks,
                             now=datetime.now())
    except Exception as e:
        flash(f'Error loading tasks: {e}', 'error')
        return render_template('index.html',
                             next_task=None,
                             today_tasks=[],
                             tomorrow_tasks=[],
                             now=datetime.now())


@app.route('/add', methods=['GET', 'POST'])
def add_task():
    """Add a new task."""
    if request.method == 'POST':
        app_instance = get_todo_app()
        if not app_instance:
            return redirect(url_for('index'))

        try:
            item = request.form.get('item')
            task_type = request.form.get('task_type')
            due_date_str = request.form.get('due_date')

            # Parse due date if provided
            due_date = None
            if due_date_str:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%dT%H:%M')

            # Add task
            app_instance.add(item, task_type, due_date)
            flash('Task added successfully!', 'success')
            return redirect(url_for('index'))

        except Exception as e:
            flash(f'Error adding task: {e}', 'error')
            return render_template('add.html')

    return render_template('add.html')


@app.route('/update/<int:task_id>', methods=['GET', 'POST'])
def update_task(task_id):
    """Update an existing task."""
    app_instance = get_todo_app()
    if not app_instance:
        return redirect(url_for('index'))

    if request.method == 'POST':
        try:
            item = request.form.get('item') or None
            task_type = request.form.get('task_type') or None
            due_date_str = request.form.get('due_date')
            mark_done = request.form.get('mark_done') == 'on'

            # Parse due date if provided
            due_date = None
            if due_date_str:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%dT%H:%M')

            # Update task
            app_instance.update(task_id, item, task_type, due_date, mark_done if 'mark_done' in request.form else None)
            flash('Task updated successfully!', 'success')
            return redirect(url_for('index'))

        except Exception as e:
            flash(f'Error updating task: {e}', 'error')
            return render_template('update.html', task_id=task_id)

    # GET request - show form with current task data
    try:
        cursor = app_instance.connection.cursor()
        cursor.execute("SELECT * FROM ToDoData WHERE id = %s AND userid = USER()", (task_id,))
        task = cursor.fetchone()
        cursor.close()

        if not task:
            flash('Task not found', 'error')
            return redirect(url_for('index'))

        return render_template('update.html', task=task)

    except Exception as e:
        flash(f'Error loading task: {e}', 'error')
        return redirect(url_for('index'))


@app.route('/delete/<int:task_id>', methods=['POST'])
def delete_task(task_id):
    """Delete a task."""
    app_instance = get_todo_app()
    if not app_instance:
        return redirect(url_for('index'))

    try:
        app_instance.delete(task_id)
        flash('Task deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting task: {e}', 'error')

    return redirect(url_for('index'))


@app.route('/today')
def today_tasks():
    """Display tasks due today."""
    app_instance = get_todo_app()
    if not app_instance:
        return render_template('error.html', message='Failed to connect to database')

    try:
        tasks = app_instance.today()
        return render_template('tasks.html', tasks=tasks, title="Today's Tasks", now=datetime.now())
    except Exception as e:
        flash(f'Error loading today\'s tasks: {e}', 'error')
        return render_template('tasks.html', tasks=[], title="Today's Tasks", now=datetime.now())


@app.route('/tomorrow')
def tomorrow_tasks():
    """Display tasks due tomorrow."""
    app_instance = get_todo_app()
    if not app_instance:
        return render_template('error.html', message='Failed to connect to database')

    try:
        tasks = app_instance.tomorrow()
        return render_template('tasks.html', tasks=tasks, title="Tomorrow's Tasks", now=datetime.now())
    except Exception as e:
        flash(f'Error loading tomorrow\'s tasks: {e}', 'error')
        return render_template('tasks.html', tasks=[], title="Tomorrow's Tasks", now=datetime.now())


@app.route('/next')
def next_task():
    """Display the next most important task."""
    app_instance = get_todo_app()
    if not app_instance:
        return render_template('error.html', message='Failed to connect to database')

    try:
        task = app_instance.next()
        return render_template('next.html', task=task, now=datetime.now())
    except Exception as e:
        flash(f'Error loading next task: {e}', 'error')
        return render_template('next.html', task=None, now=datetime.now())


@app.teardown_appcontext
def cleanup(error):
    """Close database connection when app context ends."""
    global todo_app
    if todo_app:
        todo_app.close()
        todo_app = None


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
