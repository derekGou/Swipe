"""
Test suite for the next() function
==================================

Tests for the next() function with MySQL backend.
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


class TestTodoNext:
    """Test cases for the next() function."""
    
    @patch('todo.pymysql.connect')
    def test_next_task_basic(self, mock_connect):
        """Test getting next task when tasks exist."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task returned
        mock_task = {
            'id': 1,
            'item': 'Test task',
            'type': 'work',
            'started': datetime(2025, 10, 1, 9, 0, 0),
            'due': datetime(2025, 10, 5, 17, 0, 0),
            'done': None
        }
        mock_cursor.fetchone.return_value = mock_task
        
        # Create TodoApp instance
        app = TodoApp()
        
        # Test getting next task
        result = app.next()
        
        # Assertions
        assert result is not None
        assert result == mock_task
        assert result['id'] == 1
        assert result['item'] == 'Test task'
        assert result['type'] == 'work'
        assert result['done'] is None
        
        # Check the SQL query was called
        mock_cursor.execute.assert_called_once()
        call_args = mock_cursor.execute.call_args[0][0]
        
        # Verify it's querying for incomplete tasks with proper ordering
        assert "WHERE done IS NULL" in call_args
        assert "ORDER BY" in call_args
        assert "LIMIT 1" in call_args
        
        mock_cursor.close.assert_called_once()
    
    @patch('todo.pymysql.connect')
    def test_next_task_no_tasks(self, mock_connect):
        """Test getting next task when no tasks exist."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock no task returned
        mock_cursor.fetchone.return_value = None
        
        app = TodoApp()
        result = app.next()
        
        # Assertions
        assert result is None
        mock_cursor.execute.assert_called_once()
        mock_cursor.close.assert_called_once()
    
    @patch('todo.pymysql.connect')
    def test_next_task_overdue_priority(self, mock_connect):
        """Test that overdue tasks are prioritized."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock overdue task returned
        overdue_date = datetime.now() - timedelta(days=1)
        mock_task = {
            'id': 2,
            'item': 'Overdue task',
            'type': 'urgent',
            'started': datetime(2025, 9, 30, 9, 0, 0),
            'due': overdue_date,
            'done': None
        }
        mock_cursor.fetchone.return_value = mock_task
        
        app = TodoApp()
        result = app.next()
        
        # Assertions
        assert result is not None
        assert result['item'] == 'Overdue task'
        assert result['due'] == overdue_date
        
        # Check that the query handles overdue logic
        call_args = mock_cursor.execute.call_args[0][0]
        assert "due <= NOW()" in call_args
    
    @patch('todo.pymysql.connect')
    def test_next_task_excludes_completed(self, mock_connect):
        """Test that completed tasks are excluded."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task returned (should be incomplete)
        mock_task = {
            'id': 3,
            'item': 'Pending task',
            'type': 'work',
            'started': datetime(2025, 10, 1, 9, 0, 0),
            'due': None,
            'done': None  # Not completed
        }
        mock_cursor.fetchone.return_value = mock_task
        
        app = TodoApp()
        result = app.next()
        
        # Assertions
        assert result is not None
        assert result['done'] is None
        
        # Verify query excludes completed tasks
        call_args = mock_cursor.execute.call_args[0][0]
        assert "WHERE done IS NULL" in call_args
    
    @patch('todo.pymysql.connect')
    def test_next_task_priority_ordering(self, mock_connect):
        """Test that tasks are ordered by priority (overdue, due date, started date)."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        mock_task = {
            'id': 4,
            'item': 'Priority task',
            'type': 'work',
            'started': datetime(2025, 10, 1, 9, 0, 0),
            'due': datetime(2025, 10, 3, 17, 0, 0),
            'done': None
        }
        mock_cursor.fetchone.return_value = mock_task
        
        app = TodoApp()
        result = app.next()
        
        # Check that the query uses proper case-based ordering
        call_args = mock_cursor.execute.call_args[0][0]
        assert "CASE" in call_args
        assert "ORDER BY" in call_args
        # Should prioritize: overdue (0), future due dates (1), no due dates (2)
        assert "WHEN due IS NOT NULL AND due <= NOW() THEN 0" in call_args
        assert "WHEN due IS NOT NULL THEN 1" in call_args
        assert "ELSE 2" in call_args
    
    @patch('todo.pymysql.connect')
    def test_next_task_database_error(self, mock_connect):
        """Test handling of database errors during next()."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock database error
        mock_cursor.execute.side_effect = Exception("Database error")
        
        app = TodoApp()
        
        with pytest.raises(Exception, match="Failed to get next task"):
            app.next()
    
    @patch('todo.pymysql.connect')
    def test_next_convenience_function(self, mock_connect):
        """Test the next() method with auto-close."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        mock_task = {
            'id': 5,
            'item': 'Convenience test',
            'type': 'test',
            'started': datetime(2025, 10, 1, 9, 0, 0),
            'due': None,
            'done': None
        }
        mock_cursor.fetchone.return_value = mock_task
        
        # Test using TodoApp with immediate close
        app = TodoApp()
        result = app.next()
        app.close()
        
        # Assertions
        assert result is not None
        assert result['item'] == 'Convenience test'
        mock_connection.close.assert_called()  # Verify connection was closed
    
    @patch('todo.pymysql.connect')
    def test_next_task_dict_conversion(self, mock_connect):
        """Test that returned row is properly converted to dict."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock row data (as would be returned by DictCursor)
        mock_row = {
            'id': 6,
            'item': 'Dict test task',
            'type': 'test',
            'started': datetime(2025, 10, 1, 10, 0, 0),
            'due': datetime(2025, 10, 10, 12, 0, 0),
            'done': None
        }
        mock_cursor.fetchone.return_value = mock_row
        
        app = TodoApp()
        result = app.next()
        
        # Verify result is a proper dict with all expected keys
        assert isinstance(result, dict)
        assert 'id' in result
        assert 'item' in result
        assert 'type' in result
        assert 'started' in result
        assert 'due' in result
        assert 'done' in result
        
        # Verify values match
        assert result['id'] == 6
        assert result['item'] == 'Dict test task'
        assert result['type'] == 'test'


@pytest.mark.skipif(not is_integration_tests_enabled(), reason="Integration tests disabled in config")
class TestTodoNextIntegration:
    """Integration tests for the next() function using real MySQL database."""
    
    @classmethod
    def setup_class(cls):
        """Set up test table before running integration tests."""
        try:
            setup_test_table()
            db_config = get_test_db_config()
            print(f"Test table set up successfully in database '{db_config['database']}'")
        except Exception as e:
            pytest.skip(f"Could not set up test table: {e}")
    
    def test_next_task_real_database(self):
        """Test getting next task with real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add test tasks with different priorities
            app.add("Future task", "work", due_date=datetime(2025, 12, 31, 23, 59, 0))
            app.add("No due date task", "personal")
            
            # Get next task
            result = app.next()
            
            # Should return a task
            assert result is not None
            assert isinstance(result, dict)
            assert 'id' in result
            assert 'item' in result
            assert 'type' in result
            assert 'started' in result
            assert 'due' in result
            assert 'done' in result
            
            # Should be one of our test tasks
            assert result['item'] in ["Future task", "No due date task"]
            assert result['done'] is None  # Should be incomplete
            
        finally:
            cleanup_test_data(db_config, "Future task%")
            cleanup_test_data(db_config, "No due date task%")
            app.close()
    
    def test_next_task_priority_order_real_database(self):
        """Test priority ordering with real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks with different priorities
            now = datetime.now()
            overdue_date = now - timedelta(hours=1)  # 1 hour overdue
            future_date = now + timedelta(days=1)    # 1 day in future
            
            app.add("Overdue task", "urgent", due_date=overdue_date)
            app.add("Future task", "work", due_date=future_date)
            app.add("No due task", "personal")  # No due date
            
            # Get next task - should be the overdue one
            result = app.next()
            
            assert result is not None
            assert result['item'] == "Overdue task"
            assert result['due'] is not None
            assert result['due'] <= now  # Confirms it's overdue
            
        finally:
            cleanup_test_data(db_config, "Overdue task%")
            cleanup_test_data(db_config, "Future task%")
            cleanup_test_data(db_config, "No due task%")
            app.close()
    
    def test_next_excludes_completed_real_database(self):
        """Test that completed tasks are excluded in real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add tasks
            app.add("Incomplete task", "work")
            app.add("Task to complete", "work")
            
            # Get task IDs
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Task to complete",))
            row = cursor.fetchone()
            task_id = row['id'] if row else None
            cursor.close()
            connection.close()
            
            assert task_id is not None
            
            # Mark one task as completed
            app.update(task_id, mark_done=True)
            
            # Get next task - should be the incomplete one
            result = app.next()
            
            assert result is not None
            assert result['item'] == "Incomplete task"
            assert result['done'] is None
            
        finally:
            cleanup_test_data(db_config, "Incomplete task%")
            cleanup_test_data(db_config, "Task to complete%")
            app.close()
    
    def test_next_no_tasks_real_database(self):
        """Test next() when no pending tasks exist in real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Clean up any existing test data first
            cleanup_test_data(db_config, "Test next empty%")
            
            # Add and immediately complete a task
            app.add("Test next empty", "work")
            
            # Get task ID and mark as done
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Test next empty",))
            row = cursor.fetchone()
            task_id = row['id'] if row else None
            cursor.close()
            connection.close()
            
            if task_id:
                app.update(task_id, mark_done=True)
            
            # Should return None since all tasks are completed
            result = app.next()
            assert result is None
            
        finally:
            cleanup_test_data(db_config, "Test next empty%")
            app.close()
    
    def test_next_convenience_function_real_database(self):
        """Test the next() method with real database using TodoApp."""
        db_config = get_test_db_config()
        
        app = TodoApp(**db_config)
        try:
            # Add a task using TodoApp
            app.add("Convenience next test", "test")
            
            # Get next task using TodoApp method
            result = app.next()
            
            assert result is not None
            assert result['item'] == "Convenience next test"
            assert result['type'] == "test"
            assert result['done'] is None
            
        finally:
            app.close()
            cleanup_test_data(db_config, "Convenience next test%")
    
    def test_next_multiple_overdue_tasks_real_database(self):
        """Test ordering of multiple overdue tasks in real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add multiple overdue tasks with different due dates
            now = datetime.now()
            oldest_overdue = now - timedelta(days=2)  # 2 days overdue (should be first)
            newer_overdue = now - timedelta(hours=1)  # 1 hour overdue
            
            app.add("Newer overdue task", "work", due_date=newer_overdue)
            app.add("Oldest overdue task", "urgent", due_date=oldest_overdue)
            
            # Get next task - should be the oldest overdue one
            result = app.next()
            
            assert result is not None
            assert result['item'] == "Oldest overdue task"
            # Check that it's the right due date (allowing for microsecond differences from DB)
            assert result['due'] is not None
            assert abs((result['due'] - oldest_overdue).total_seconds()) < 1  # Within 1 second
            
        finally:
            cleanup_test_data(db_config, "Newer overdue task%")
            cleanup_test_data(db_config, "Oldest overdue task%")
            app.close()


if __name__ == "__main__":
    # Run both unit tests and integration tests
    pytest.main([__file__, "-v", "-k", "not Integration"])  # Run unit tests first
    print("\n" + "="*50)
    print("Running Integration Tests (requires MySQL)")
    print("="*50)
    pytest.main([__file__, "-v", "-k", "Integration"])  # Then run integration tests
