"""
Test suite for the tomorrow() function
======================================

Tests for the tomorrow() function with MySQL backend.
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


class TestTodoTomorrow:
    """Test cases for the tomorrow() function."""
    
    @patch('todo.pymysql.connect')
    def test_tomorrow_returns_list(self, mock_connect):
        """Test that tomorrow() returns a list."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock empty result
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.tomorrow()
        
        # Should return a list (even if empty)
        assert isinstance(result, list)
        assert len(result) == 0
    
    @patch('todo.pymysql.connect')
    def test_tomorrow_with_tasks(self, mock_connect):
        """Test tomorrow() returns tasks due tomorrow."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock tasks due tomorrow
        tomorrow = (datetime.now() + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
        mock_tasks = [
            {
                'id': 1,
                'item': 'Morning task tomorrow',
                'type': 'work',
                'started': datetime.now(),
                'due': tomorrow,
                'done': None
            },
            {
                'id': 2,
                'item': 'Afternoon task tomorrow',
                'type': 'personal',
                'started': datetime.now(),
                'due': tomorrow.replace(hour=14),
                'done': None
            }
        ]
        mock_cursor.fetchall.return_value = mock_tasks
        
        app = TodoApp()
        result = app.tomorrow()
        
        # Assertions
        assert isinstance(result, list)
        assert len(result) == 2
        assert result[0]['item'] == 'Morning task tomorrow'
        assert result[1]['item'] == 'Afternoon task tomorrow'
        
        # Verify SQL query
        mock_cursor.execute.assert_called_once()
        call_args = mock_cursor.execute.call_args[0][0]
        assert "DATE(due) = CURDATE() + INTERVAL 1 DAY" in call_args
        assert "done IS NULL" in call_args
        assert "ORDER BY due ASC" in call_args
    
    @patch('todo.pymysql.connect')
    def test_tomorrow_filters_incomplete_only(self, mock_connect):
        """Test that tomorrow() only returns incomplete tasks."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock only incomplete tasks
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.tomorrow()
        
        # Verify query filters by done IS NULL
        call_args = mock_cursor.execute.call_args[0][0]
        assert "done IS NULL" in call_args
    
    @patch('todo.pymysql.connect')
    def test_tomorrow_orders_by_due_time(self, mock_connect):
        """Test that tomorrow() orders tasks by due time."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.tomorrow()
        
        # Verify ORDER BY due ASC
        call_args = mock_cursor.execute.call_args[0][0]
        assert "ORDER BY due ASC" in call_args
    
    @patch('todo.pymysql.connect')
    def test_tomorrow_uses_interval(self, mock_connect):
        """Test that tomorrow() uses CURDATE() + INTERVAL 1 DAY for date comparison."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.tomorrow()
        
        # Verify DATE(due) = CURDATE() + INTERVAL 1 DAY is used
        call_args = mock_cursor.execute.call_args[0][0]
        assert "DATE(due) = CURDATE() + INTERVAL 1 DAY" in call_args
    
    @patch('todo.pymysql.connect')
    def test_tomorrow_returns_dict_list(self, mock_connect):
        """Test that tomorrow() returns list of dictionaries."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task with all expected keys
        tomorrow = datetime.now() + timedelta(days=1)
        mock_task = {
            'id': 1,
            'item': 'Test task',
            'type': 'test',
            'started': datetime.now(),
            'due': tomorrow,
            'done': None
        }
        mock_cursor.fetchall.return_value = [mock_task]
        
        app = TodoApp()
        result = app.tomorrow()
        
        # Verify structure
        assert isinstance(result, list)
        assert len(result) == 1
        assert isinstance(result[0], dict)
        
        # Verify all expected keys present
        expected_keys = ['id', 'item', 'type', 'started', 'due', 'done']
        for key in expected_keys:
            assert key in result[0]
    
    @patch('todo.pymysql.connect')
    def test_tomorrow_database_error(self, mock_connect):
        """Test handling of database errors during tomorrow()."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock database error
        mock_cursor.execute.side_effect = Exception("Database error")
        
        app = TodoApp()
        
        with pytest.raises(Exception, match="Failed to get tomorrow's tasks"):
            app.tomorrow()
    
    @patch('todo.pymysql.connect')
    def test_tomorrow_empty_result(self, mock_connect):
        """Test tomorrow() with no tasks returns empty list."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock no tasks
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.tomorrow()
        
        assert result == []
        assert isinstance(result, list)
    
    @patch('todo.pymysql.connect')
    def test_tomorrow_cursor_closed(self, mock_connect):
        """Test that cursor is properly closed after tomorrow()."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        mock_cursor.fetchall.return_value = []
        
        app = TodoApp()
        result = app.tomorrow()
        
        # Verify cursor was closed
        mock_cursor.close.assert_called_once()


@pytest.mark.skipif(not is_integration_tests_enabled(), reason="Integration tests disabled in config")
class TestTodoTomorrowIntegration:
    """Integration tests for the tomorrow() function using real MySQL database."""
    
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
    
    def test_tomorrow_real_database(self):
        """Test getting tomorrow's tasks with real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks for tomorrow
            now = datetime.now()
            tomorrow_morning = (now + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
            tomorrow_afternoon = (now + timedelta(days=1)).replace(hour=14, minute=0, second=0, microsecond=0)
            
            app.add("Morning task tomorrow", "work", tomorrow_morning)
            app.add("Afternoon task tomorrow", "personal", tomorrow_afternoon)
            
            # Get tomorrow's tasks
            result = app.tomorrow()
            
            # Assertions
            assert isinstance(result, list)
            assert len(result) == 2
            
            # Should be ordered by time
            assert result[0]['item'] == "Morning task tomorrow"
            assert result[1]['item'] == "Afternoon task tomorrow"
            
            # All should be incomplete
            for task in result:
                assert task['done'] is None
            
        finally:
            cleanup_test_data(db_config, "%task tomorrow%")
            app.close()
    
    def test_tomorrow_excludes_other_dates(self):
        """Test that tomorrow() excludes tasks from other dates."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks for different dates
            now = datetime.now()
            today = now.replace(hour=10, minute=0, second=0, microsecond=0)
            tomorrow = (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
            day_after = (now + timedelta(days=2)).replace(hour=10, minute=0, second=0, microsecond=0)
            
            app.add("Task for today", "work", today)
            app.add("Task for tomorrow", "work", tomorrow)
            app.add("Task for day after", "work", day_after)
            
            # Get tomorrow's tasks
            result = app.tomorrow()
            
            # Should only return tomorrow's task
            assert len(result) == 1
            assert result[0]['item'] == "Task for tomorrow"
            
        finally:
            cleanup_test_data(db_config, "Task for today%")
            cleanup_test_data(db_config, "Task for tomorrow%")
            cleanup_test_data(db_config, "Task for day after%")
            app.close()
    
    def test_tomorrow_excludes_completed_tasks(self):
        """Test that tomorrow() excludes completed tasks."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks for tomorrow
            now = datetime.now()
            tomorrow = (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
            
            app.add("Incomplete task tomorrow", "work", tomorrow)
            app.add("Completed task tomorrow", "work", tomorrow)
            
            # Get task IDs
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Completed task tomorrow",))
            row = cursor.fetchone()
            completed_task_id = row['id'] if row else None
            cursor.close()
            connection.close()
            
            # Mark one task as completed
            if completed_task_id:
                app.update(completed_task_id, mark_done=True)
            
            # Get tomorrow's tasks
            result = app.tomorrow()
            
            # Should only return incomplete task
            assert len(result) == 1
            assert result[0]['item'] == "Incomplete task tomorrow"
            assert result[0]['done'] is None
            
        finally:
            cleanup_test_data(db_config, "%task tomorrow%")
            app.close()
    
    def test_tomorrow_excludes_no_due_date(self):
        """Test that tomorrow() excludes tasks without due dates."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks
            now = datetime.now()
            tomorrow = (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
            
            app.add("Task with due date tomorrow", "work", tomorrow)
            app.add("Task without due date", "work")  # No due date
            
            # Get tomorrow's tasks
            result = app.tomorrow()
            
            # Should only return task with tomorrow's due date
            assert len(result) == 1
            assert result[0]['item'] == "Task with due date tomorrow"
            
        finally:
            cleanup_test_data(db_config, "Task with due date tomorrow%")
            cleanup_test_data(db_config, "Task without due date%")
            app.close()
    
    def test_tomorrow_empty_when_no_tasks(self):
        """Test tomorrow() returns empty list when no tasks due tomorrow."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Clean up to ensure no tasks
            cleanup_test_data(db_config, "%")
            
            # Get tomorrow's tasks
            result = app.tomorrow()
            
            # Should return empty list
            assert result == []
            assert isinstance(result, list)
            
        finally:
            app.close()
    
    def test_tomorrow_multiple_times_same_date(self):
        """Test tomorrow() with multiple tasks at different times."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add multiple tasks for tomorrow at different times
            now = datetime.now()
            tomorrow_base = now + timedelta(days=1)
            times = [
                tomorrow_base.replace(hour=8, minute=0, second=0, microsecond=0),
                tomorrow_base.replace(hour=12, minute=0, second=0, microsecond=0),
                tomorrow_base.replace(hour=16, minute=0, second=0, microsecond=0),
                tomorrow_base.replace(hour=20, minute=0, second=0, microsecond=0),
            ]
            
            for i, time in enumerate(times):
                app.add(f"Tomorrow task at {time.hour}:00", "work", time)
            
            # Get tomorrow's tasks
            result = app.tomorrow()
            
            # Should return all 4 tasks
            assert len(result) == 4
            
            # Should be ordered by time (earliest first)
            for i in range(len(result) - 1):
                assert result[i]['due'] <= result[i + 1]['due']
            
        finally:
            cleanup_test_data(db_config, "Tomorrow task at%")
            app.close()
    
    def test_tomorrow_convenience_function(self):
        """Test the tomorrow() method with real database using TodoApp."""
        db_config = get_test_db_config()
        
        app = TodoApp(**db_config)
        try:
            # Add a task for tomorrow
            now = datetime.now()
            tomorrow = (now + timedelta(days=1)).replace(hour=15, minute=0, second=0, microsecond=0)
            app.add("Convenience tomorrow test", "test", tomorrow)
            
            # Get tomorrow's tasks using TodoApp method
            result = app.tomorrow()
            
            assert isinstance(result, list)
            assert len(result) == 1
            assert result[0]['item'] == "Convenience tomorrow test"
            assert result[0]['type'] == "test"
            assert result[0]['done'] is None
            
        finally:
            cleanup_test_data(db_config, "Convenience tomorrow test%")
            app.close()
    
    def test_tomorrow_return_structure(self):
        """Test that tomorrow() returns correct data structure."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add a task for tomorrow
            now = datetime.now()
            tomorrow = (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
            app.add("Structure test task", "test", tomorrow)
            
            # Get tomorrow's tasks
            result = app.tomorrow()
            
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
    
    def test_tomorrow_excludes_today(self):
        """Test that tomorrow() specifically excludes today's tasks."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks for today and tomorrow
            now = datetime.now()
            today = now.replace(hour=10, minute=0, second=0, microsecond=0)
            tomorrow = (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
            
            app.add("Today's task", "work", today)
            app.add("Tomorrow's task", "work", tomorrow)
            
            # Get tomorrow's tasks
            result = app.tomorrow()
            
            # Should only return tomorrow's task, not today's
            assert len(result) == 1
            assert result[0]['item'] == "Tomorrow's task"
            
        finally:
            cleanup_test_data(db_config, "Today's task%")
            cleanup_test_data(db_config, "Tomorrow's task%")
            app.close()


if __name__ == "__main__":
    # Run both unit tests and integration tests
    pytest.main([__file__, "-v", "-k", "not Integration"])  # Run unit tests first
    print("\n" + "="*50)
    print("Running Integration Tests (requires MySQL)")
    print("="*50)
    pytest.main([__file__, "-v", "-k", "Integration"])  # Then run integration tests
