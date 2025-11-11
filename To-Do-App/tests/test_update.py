"""
Test suite for the update() function
===================================

Tests for the update() function with MySQL backend.
Includes both unit tests (with mocks) and integration tests (with real database).
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
import sys
import os
import pymysql

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from todo import TodoApp
from setup_database import setup_database

# Import test utilities
from test_utils import (
    get_test_db_config, 
    is_integration_tests_enabled,
    setup_test_table,
    cleanup_test_data
)


class TestTodoUpdate:
    """Test cases for the update() function."""
    
    @patch('todo.pymysql.connect')
    def test_update_task_item(self, mock_connect):
        """Test updating task item description."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task exists
        mock_cursor.fetchone.return_value = {'id': 1}
        
        # Create TodoApp instance
        app = TodoApp()
        
        # Test updating task item
        result = app.update(1, item="Updated task description")
        
        # Assertions
        assert result is True
        
        # Check that existence check was called
        assert mock_cursor.execute.call_count == 2  # Check existence + update
        
        # Check the update query
        update_call = mock_cursor.execute.call_args_list[1]
        query = update_call[0][0]
        values = update_call[0][1]
        
        assert "UPDATE ToDoData SET item = %s WHERE id = %s" in query
        assert values == ["Updated task description", 1]
        
        mock_connection.commit.assert_called_once()
        mock_cursor.close.assert_called()
    
    @patch('todo.pymysql.connect')
    def test_update_task_type(self, mock_connect):
        """Test updating task type."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        mock_cursor.fetchone.return_value = {'id': 1}
        
        app = TodoApp()
        result = app.update(1, task_type="work")
        
        assert result is True
        update_call = mock_cursor.execute.call_args_list[1]
        query = update_call[0][0]
        values = update_call[0][1]
        
        assert "UPDATE ToDoData SET type = %s WHERE id = %s" in query
        assert values == ["work", 1]
    
    @patch('todo.pymysql.connect')
    def test_update_task_due_date(self, mock_connect):
        """Test updating task due date."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        mock_cursor.fetchone.return_value = {'id': 1}
        
        app = TodoApp()
        due_date = datetime(2025, 12, 25, 10, 0, 0)
        result = app.update(1, due_date=due_date)
        
        assert result is True
        update_call = mock_cursor.execute.call_args_list[1]
        query = update_call[0][0]
        values = update_call[0][1]
        
        assert "UPDATE ToDoData SET due = %s WHERE id = %s" in query
        assert values == [due_date, 1]
    
    @patch('todo.pymysql.connect')
    def test_update_task_mark_done(self, mock_connect):
        """Test marking task as done."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        mock_cursor.fetchone.return_value = {'id': 1}
        
        app = TodoApp()
        
        with patch('todo.datetime') as mock_datetime:
            mock_now = datetime(2025, 10, 2, 15, 30, 0)
            mock_datetime.now.return_value = mock_now
            
            result = app.update(1, mark_done=True)
            
            assert result is True
            update_call = mock_cursor.execute.call_args_list[1]
            query = update_call[0][0]
            values = update_call[0][1]
            
            assert "UPDATE ToDoData SET done = %s WHERE id = %s" in query
            assert values == [mock_now, 1]
    
    @patch('todo.pymysql.connect')
    def test_update_task_mark_not_done(self, mock_connect):
        """Test marking task as not done."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        mock_cursor.fetchone.return_value = {'id': 1}
        
        app = TodoApp()
        result = app.update(1, mark_done=False)
        
        assert result is True
        update_call = mock_cursor.execute.call_args_list[1]
        query = update_call[0][0]
        values = update_call[0][1]
        
        assert "UPDATE ToDoData SET done = %s WHERE id = %s" in query
        assert values == [None, 1]
    
    @patch('todo.pymysql.connect')
    def test_update_multiple_fields(self, mock_connect):
        """Test updating multiple fields at once."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        mock_cursor.fetchone.return_value = {'id': 1}
        
        app = TodoApp()
        due_date = datetime(2025, 12, 25, 10, 0, 0)
        
        with patch('todo.datetime') as mock_datetime:
            mock_now = datetime(2025, 10, 2, 15, 30, 0)
            mock_datetime.now.return_value = mock_now
            
            result = app.update(1, item="Updated task", task_type="personal", 
                              due_date=due_date, mark_done=True)
            
            assert result is True
            update_call = mock_cursor.execute.call_args_list[1]
            query = update_call[0][0]
            values = update_call[0][1]
            
            # Check all fields are in the query
            assert "item = %s" in query
            assert "type = %s" in query
            assert "due = %s" in query
            assert "done = %s" in query
            assert "WHERE id = %s" in query
            
            expected_values = ["Updated task", "personal", due_date, mock_now, 1]
            assert values == expected_values
    
    @patch('todo.pymysql.connect')
    def test_update_invalid_task_id_none(self, mock_connect):
        """Test update with None task ID."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="Task ID must be a positive integer"):
            app.update(None, item="Test")
    
    @patch('todo.pymysql.connect')
    def test_update_invalid_task_id_zero(self, mock_connect):
        """Test update with zero task ID."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="Task ID must be a positive integer"):
            app.update(0, item="Test")
    
    @patch('todo.pymysql.connect')
    def test_update_invalid_task_id_negative(self, mock_connect):
        """Test update with negative task ID."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="Task ID must be a positive integer"):
            app.update(-1, item="Test")
    
    @patch('todo.pymysql.connect')
    def test_update_no_fields_provided(self, mock_connect):
        """Test update with no fields to update."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="At least one field must be provided for update"):
            app.update(1)
    
    @patch('todo.pymysql.connect')
    def test_update_empty_item(self, mock_connect):
        """Test update with empty item description."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="Item description cannot be empty"):
            app.update(1, item="")
    
    @patch('todo.pymysql.connect')
    def test_update_empty_task_type(self, mock_connect):
        """Test update with empty task type."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="Task type cannot be empty"):
            app.update(1, task_type="")
    
    @patch('todo.pymysql.connect')
    def test_update_whitespace_trimming(self, mock_connect):
        """Test that whitespace is trimmed from item and task_type."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        mock_cursor.fetchone.return_value = {'id': 1}
        
        app = TodoApp()
        result = app.update(1, item="  Updated task  ", task_type="  work  ")
        
        assert result is True
        update_call = mock_cursor.execute.call_args_list[1]
        values = update_call[0][1]
        
        # Check values were trimmed
        assert "Updated task" in values
        assert "work" in values
        assert "  Updated task  " not in values
        assert "  work  " not in values
    
    @patch('todo.pymysql.connect')
    def test_update_task_not_found(self, mock_connect):
        """Test update with non-existent task ID."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task does not exist
        mock_cursor.fetchone.return_value = None
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="Task with ID 999 not found"):
            app.update(999, item="Test")
    
    @patch('todo.pymysql.connect')
    def test_update_database_error(self, mock_connect):
        """Test handling of database errors during update."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task exists but update fails
        mock_cursor.fetchone.return_value = {'id': 1}
        mock_cursor.execute.side_effect = [None, Exception("Database error")]
        
        app = TodoApp()
        
        with pytest.raises(Exception, match="Failed to update task"):
            app.update(1, item="Test")
        
        # Verify rollback was called
        mock_connection.rollback.assert_called_once()
    
    @patch('todo.pymysql.connect')
    def test_update_connection_closure(self, mock_connect):
        """Test that connection is properly managed during update."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        mock_cursor.fetchone.return_value = {'id': 1}
        
        # Test update with connection management
        app = TodoApp()
        result = app.update(1, item="Connection test", task_type="test")
        
        # Assertions
        assert result is True
        app.close()
        mock_connection.close.assert_called()  # Verify connection can be closed


@pytest.mark.skipif(not is_integration_tests_enabled(), reason="Integration tests disabled in config")
class TestTodoUpdateIntegration:
    """Integration tests for the update() function using real MySQL database."""
    
    @classmethod
    def setup_class(cls):
        """Set up test table before running integration tests."""
        try:
            setup_test_table()
            db_config = get_test_db_config()
            print(f"Test table set up successfully in database '{db_config['database']}'")
        except Exception as e:
            pytest.skip(f"Could not set up test table: {e}")
    
    def test_update_task_real_database(self):
        """Test updating a task in real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # First add a task to update
            app.add("Original task", "work")
            
            # Get the task ID
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Original task",))
            row = cursor.fetchone()
            task_id = row['id'] if row else None
            cursor.close()
            connection.close()
            
            assert task_id is not None
            
            # Update the task
            result = app.update(task_id, item="Updated task", task_type="personal")
            assert result is True
            
            # Verify the update
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT item, type FROM ToDoData WHERE id = %s", (task_id,))
            row = cursor.fetchone()
            
            assert row is not None
            assert row['item'] == "Updated task"
            assert row['type'] == "personal"
            
            cursor.close()
            connection.close()
            
        finally:
            cleanup_test_data(db_config, "Original task%")
            cleanup_test_data(db_config, "Updated task%")
            app.close()
    
    def test_update_mark_done_real_database(self):
        """Test marking task as done in real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add a task
            app.add("Task to complete", "work")
            
            # Get the task ID
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Task to complete",))
            row = cursor.fetchone()
            task_id = row['id'] if row else None
            cursor.close()
            connection.close()
            
            assert task_id is not None
            
            # Mark as done
            result = app.update(task_id, mark_done=True)
            assert result is True
            
            # Verify the task is marked as done
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT done FROM ToDoData WHERE id = %s", (task_id,))
            row = cursor.fetchone()
            
            assert row is not None
            assert row['done'] is not None  # Should have a timestamp
            
            cursor.close()
            connection.close()
            
            # Mark as not done
            result = app.update(task_id, mark_done=False)
            assert result is True
            
            # Verify the task is not done
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT done FROM ToDoData WHERE id = %s", (task_id,))
            row = cursor.fetchone()
            
            assert row is not None
            assert row['done'] is None
            
            cursor.close()
            connection.close()
            
        finally:
            cleanup_test_data(db_config, "Task to complete%")
            app.close()
    
    def test_update_due_date_real_database(self):
        """Test updating due date in real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add a task
            app.add("Task with due date", "personal")
            
            # Get the task ID
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Task with due date",))
            row = cursor.fetchone()
            task_id = row['id'] if row else None
            cursor.close()
            connection.close()
            
            assert task_id is not None
            
            # Update due date
            due_date = datetime(2025, 12, 25, 15, 30, 0)
            result = app.update(task_id, due_date=due_date)
            assert result is True
            
            # Verify the due date
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT due FROM ToDoData WHERE id = %s", (task_id,))
            row = cursor.fetchone()
            
            assert row is not None
            assert row['due'] == due_date
            
            cursor.close()
            connection.close()
            
        finally:
            cleanup_test_data(db_config, "Task with due date%")
            app.close()
    
    def test_update_multiple_fields_real_database(self):
        """Test updating multiple fields at once with real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add a task using TodoApp
            app.add("Multi-field update test", "work")
            
            # Get the task ID
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Multi-field update test",))
            row = cursor.fetchone()
            task_id = row['id'] if row else None
            cursor.close()
            connection.close()
            
            assert task_id is not None
            
            # Update multiple fields
            due_date = datetime(2025, 12, 31, 23, 59, 0)
            result = app.update(task_id, item="Updated multi-field", task_type="personal", 
                              due_date=due_date, mark_done=True)
            assert result is True
            
            # Verify all updates
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT item, type, due, done FROM ToDoData WHERE id = %s", (task_id,))
            row = cursor.fetchone()
            
            assert row is not None
            assert row['item'] == "Updated multi-field"
            assert row['type'] == "personal"
            assert row['due'] == due_date
            assert row['done'] is not None  # Should be marked as done
            
            cursor.close()
            connection.close()
            
        finally:
            cleanup_test_data(db_config, "Multi-field update test%")
            cleanup_test_data(db_config, "Updated multi-field%")
            app.close()
    
    def test_update_validation_real_database(self):
        """Test validation errors with real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Test invalid task ID
            with pytest.raises(ValueError, match="Task with ID 99999 not found"):
                app.update(99999, item="Test")
            
            # Test empty fields
            with pytest.raises(ValueError, match="Item description cannot be empty"):
                app.update(1, item="")
            
            with pytest.raises(ValueError, match="Task type cannot be empty"):
                app.update(1, task_type="")
            
            # Test no fields provided
            with pytest.raises(ValueError, match="At least one field must be provided for update"):
                app.update(1)
            
        finally:
            app.close()


if __name__ == "__main__":
    # Run both unit tests and integration tests
    pytest.main([__file__, "-v", "-k", "not Integration"])  # Run unit tests first
    print("\n" + "="*50)
    print("Running Integration Tests (requires MySQL)")
    print("="*50)
    pytest.main([__file__, "-v", "-k", "Integration"])  # Then run integration tests
