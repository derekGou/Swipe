"""
Test suite for the today() function
===================================

Tests for the today() function with MySQL backend.
Includes both unit tests (with mocks) and integration tests (with real database).
"""

import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta
import sys
import os
import pymysql

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from todo import TodoApp

# Import test utilities
from test_utils import (
    get_test_db_config, 
    is_integration_tests_enabled,
    setup_test_table,
    cleanup_test_data
)


class TestTodoToday:
    """Test cases for the today() function."""
    
    @patch('todo.pymysql.connect')
    def test_today_returns_list(self, mock_connect):
        """Test that today() returns a list."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock empty result
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.today()
        
        # Should return a list (even if empty)
        assert isinstance(result, list)
        assert len(result) == 0
    
    @patch('todo.pymysql.connect')
    def test_today_with_tasks(self, mock_connect):
        """Test today() returns tasks due today."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock tasks due today
        today = datetime.now().replace(hour=10, minute=0, second=0, microsecond=0)
        mock_tasks = [
            {
                'id': 1,
                'item': 'Morning task',
                'type': 'work',
                'started': datetime.now(),
                'due': today,
                'done': None
            },
            {
                'id': 2,
                'item': 'Afternoon task',
                'type': 'personal',
                'started': datetime.now(),
                'due': today.replace(hour=14),
                'done': None
            }
        ]
        mock_cursor.fetchall.return_value = mock_tasks
        
        app = TodoApp()
        result = app.today()
        
        # Assertions
        assert isinstance(result, list)
        assert len(result) == 2
        assert result[0]['item'] == 'Morning task'
        assert result[1]['item'] == 'Afternoon task'
        
        # Verify SQL query
        mock_cursor.execute.assert_called_once()
        call_args = mock_cursor.execute.call_args[0][0]
        assert "DATE(due) = CURDATE()" in call_args
        assert "done IS NULL" in call_args
        assert "ORDER BY due ASC" in call_args
    
    @patch('todo.pymysql.connect')
    def test_today_filters_incomplete_only(self, mock_connect):
        """Test that today() only returns incomplete tasks."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock only incomplete tasks
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.today()
        
        # Verify query filters by done IS NULL
        call_args = mock_cursor.execute.call_args[0][0]
        assert "done IS NULL" in call_args
    
    @patch('todo.pymysql.connect')
    def test_today_orders_by_due_time(self, mock_connect):
        """Test that today() orders tasks by due time."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.today()
        
        # Verify ORDER BY due ASC
        call_args = mock_cursor.execute.call_args[0][0]
        assert "ORDER BY due ASC" in call_args
    
    @patch('todo.pymysql.connect')
    def test_today_uses_curdate(self, mock_connect):
        """Test that today() uses CURDATE() for date comparison."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.today()
        
        # Verify DATE(due) = CURDATE() is used
        call_args = mock_cursor.execute.call_args[0][0]
        assert "DATE(due) = CURDATE()" in call_args
    
    @patch('todo.pymysql.connect')
    def test_today_returns_dict_list(self, mock_connect):
        """Test that today() returns list of dictionaries."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task with all expected keys
        today = datetime.now()
        mock_task = {
            'id': 1,
            'item': 'Test task',
            'type': 'test',
            'started': today,
            'due': today,
            'done': None
        }
        mock_cursor.fetchall.return_value = [mock_task]
        
        app = TodoApp()
        result = app.today()
        
        # Verify structure
        assert isinstance(result, list)
        assert len(result) == 1
        assert isinstance(result[0], dict)
        
        # Verify all expected keys present
        expected_keys = ['id', 'item', 'type', 'started', 'due', 'done']
        for key in expected_keys:
            assert key in result[0]
    
    @patch('todo.pymysql.connect')
    def test_today_database_error(self, mock_connect):
        """Test handling of database errors during today()."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock database error
        mock_cursor.execute.side_effect = Exception("Database error")
        
        app = TodoApp()
        
        with pytest.raises(Exception, match="Failed to get today's tasks"):
            app.today()
    
    @patch('todo.pymysql.connect')
    def test_today_empty_result(self, mock_connect):
        """Test today() with no tasks returns empty list."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock no tasks
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.today()
        
        assert result == []
        assert isinstance(result, list)
    
    @patch('todo.pymysql.connect')
    def test_today_cursor_closed(self, mock_connect):
        """Test that cursor is properly closed after today()."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.today()
        
        # Verify cursor was closed
        mock_cursor.close.assert_called_once()


@pytest.mark.skipif(not is_integration_tests_enabled(), reason="Integration tests disabled in config")
class TestTodoTodayIntegration:
    """Integration tests for the today() function using real MySQL database."""
    
    @classmethod
    def setup_class(cls):
        """Set up test table before running integration tests."""
        try:
            setup_test_table()
            db_config = get_test_db_config()
            print(f"Test table set up successfully in database '{db_config['database']}'")
        except Exception as e:
            pytest.skip(f"Could not set up test table: {e}")
    
    def setup_method(self):
        """Clean up test data before each test."""
        try:
            cleanup_test_data()
        except Exception as e:
            pytest.skip(f"Could not clean test data: {e}")
    
    def test_today_real_database(self):
        """Test getting today's tasks with real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks for today
            now = datetime.now()
            today_morning = now.replace(hour=9, minute=0, second=0, microsecond=0)
            today_afternoon = now.replace(hour=14, minute=0, second=0, microsecond=0)
            
            app.add("Morning task today", "work", today_morning)
            app.add("Afternoon task today", "personal", today_afternoon)
            
            # Get today's tasks
            result = app.today()
            
            # Assertions
            assert isinstance(result, list)
            assert len(result) == 2
            
            # Should be ordered by time
            assert result[0]['item'] == "Morning task today"
            assert result[1]['item'] == "Afternoon task today"
            
            # All should be incomplete
            for task in result:
                assert task['done'] is None
            
        finally:
            cleanup_test_data(db_config, "%task today%")
            app.close()
    
    def test_today_excludes_other_dates(self):
        """Test that today() excludes tasks from other dates."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks for different dates
            now = datetime.now()
            today = now.replace(hour=10, minute=0, second=0, microsecond=0)
            yesterday = (now - timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
            tomorrow = (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
            
            app.add("Task for today", "work", today)
            app.add("Task from yesterday", "work", yesterday)
            app.add("Task for tomorrow", "work", tomorrow)
            
            # Get today's tasks
            result = app.today()
            
            # Should only return today's task
            assert len(result) == 1
            assert result[0]['item'] == "Task for today"
            
        finally:
            cleanup_test_data(db_config, "Task for today%")
            cleanup_test_data(db_config, "Task from yesterday%")
            cleanup_test_data(db_config, "Task for tomorrow%")
            app.close()
    
    def test_today_excludes_completed_tasks(self):
        """Test that today() excludes completed tasks."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks for today
            now = datetime.now()
            today = now.replace(hour=10, minute=0, second=0, microsecond=0)
            
            app.add("Incomplete task today", "work", today)
            app.add("Completed task today", "work", today)
            
            # Get task IDs
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Completed task today",))
            row = cursor.fetchone()
            completed_task_id = row['id'] if row else None
            cursor.close()
            connection.close()
            
            # Mark one task as completed
            if completed_task_id:
                app.update(completed_task_id, mark_done=True)
            
            # Get today's tasks
            result = app.today()
            
            # Should only return incomplete task
            assert len(result) == 1
            assert result[0]['item'] == "Incomplete task today"
            assert result[0]['done'] is None
            
        finally:
            cleanup_test_data(db_config, "%task today%")
            app.close()
    
    def test_today_excludes_no_due_date(self):
        """Test that today() excludes tasks without due dates."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks
            now = datetime.now()
            today = now.replace(hour=10, minute=0, second=0, microsecond=0)
            
            app.add("Task with due date today", "work", today)
            app.add("Task without due date", "work")  # No due date
            
            # Get today's tasks
            result = app.today()
            
            # Should only return task with today's due date
            assert len(result) == 1
            assert result[0]['item'] == "Task with due date today"
            
        finally:
            cleanup_test_data(db_config, "Task with due date today%")
            cleanup_test_data(db_config, "Task without due date%")
            app.close()
    
    def test_today_empty_when_no_tasks(self):
        """Test today() returns empty list when no tasks due today."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Clean up to ensure no tasks
            cleanup_test_data(db_config, "%")
            
            # Get today's tasks
            result = app.today()
            
            # Should return empty list
            assert result == []
            assert isinstance(result, list)
            
        finally:
            app.close()
    
    def test_today_multiple_times_same_date(self):
        """Test today() with multiple tasks at different times."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add multiple tasks for today at different times
            now = datetime.now()
            times = [
                now.replace(hour=8, minute=0, second=0, microsecond=0),
                now.replace(hour=12, minute=0, second=0, microsecond=0),
                now.replace(hour=16, minute=0, second=0, microsecond=0),
                now.replace(hour=20, minute=0, second=0, microsecond=0),
            ]
            
            for i, time in enumerate(times):
                app.add(f"Task at {time.hour}:00", "work", time)
            
            # Get today's tasks
            result = app.today()
            
            # Should return all 4 tasks
            assert len(result) == 4
            
            # Should be ordered by time (earliest first)
            for i in range(len(result) - 1):
                assert result[i]['due'] <= result[i + 1]['due']
            
        finally:
            cleanup_test_data(db_config, "Task at%")
            app.close()
    
    def test_today_convenience_function(self):
        """Test the today() method with real database using TodoApp."""
        db_config = get_test_db_config()
        
        app = TodoApp(**db_config)
        try:
            # Add a task for today
            now = datetime.now()
            today = now.replace(hour=15, minute=0, second=0, microsecond=0)
            app.add("Convenience today test", "test", today)
            
            # Get today's tasks using TodoApp method
            result = app.today()
            
            assert isinstance(result, list)
            assert len(result) == 1
            assert result[0]['item'] == "Convenience today test"
            assert result[0]['type'] == "test"
            assert result[0]['done'] is None
            
        finally:
            cleanup_test_data(db_config, "Convenience today test%")
            app.close()
    
    def test_today_return_structure(self):
        """Test that today() returns correct data structure."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add a task for today
            now = datetime.now()
            today = now.replace(hour=10, minute=0, second=0, microsecond=0)
            app.add("Structure test task", "test", today)
            
            # Get today's tasks
            result = app.today()
            
            # Verify structure
            assert isinstance(result, list)
            assert len(result) == 1
            
            task = result[0]
            assert isinstance(task, dict)
            
            # Verify all expected keys
            expected_keys = ['id', 'item', 'type', 'started', 'due', 'done']
            for key in expected_keys:
                assert key in task, f"Missing key: {key}"
            
            # Verify data types
            assert isinstance(task['id'], int)
            assert isinstance(task['item'], str)
            assert isinstance(task['type'], str)
            assert isinstance(task['started'], datetime)
            assert isinstance(task['due'], datetime)
            assert task['done'] is None  # Should be incomplete
            
        finally:
            cleanup_test_data(db_config, "Structure test task%")
            app.close()


if __name__ == "__main__":
    # Run both unit tests and integration tests
    pytest.main([__file__, "-v", "-k", "not Integration"])  # Run unit tests first
    print("\n" + "="*50)
    print("Running Integration Tests (requires MySQL)")
    print("="*50)
    pytest.main([__file__, "-v", "-k", "Integration"])  # Then run integration tests
