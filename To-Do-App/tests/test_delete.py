"""
Test suite for the delete() function
===================================

Tests for the delete() function with MySQL backend.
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

# Import test utilities
from test_utils import (
    get_test_db_config, 
    is_integration_tests_enabled,
    setup_test_table,
    cleanup_test_data
)


class TestTodoDelete:
    """Test cases for the delete() function."""
    
    @patch('todo.pymysql.connect')
    def test_delete_existing_task(self, mock_connect):
        """Test deleting an existing task."""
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
        
        # Test deleting task
        result = app.delete(1)
        
        # Assertions
        assert result is True
        
        # Check that existence check was called
        assert mock_cursor.execute.call_count == 2  # Check existence + delete
        
        # Check the delete query
        delete_call = mock_cursor.execute.call_args_list[1]
        query = delete_call[0][0]
        values = delete_call[0][1]
        
        assert "DELETE FROM ToDoData WHERE id = %s" in query
        assert values == (1,)
        
        mock_connection.commit.assert_called_once()
        mock_cursor.close.assert_called()
    
    @patch('todo.pymysql.connect')
    def test_delete_nonexistent_task(self, mock_connect):
        """Test deleting a task that doesn't exist raises ValueError."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task doesn't exist
        mock_cursor.fetchone.return_value = None
        
        app = TodoApp()
        
        # Test deleting non-existent task
        with pytest.raises(ValueError, match="Task with ID 999 not found"):
            app.delete(999)
        
        # Verify commit was not called
        mock_connection.commit.assert_not_called()
    
    @patch('todo.pymysql.connect')
    def test_delete_invalid_task_id_zero(self, mock_connect):
        """Test deleting with task_id of 0 raises ValueError."""
        # Setup mock
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.open = True
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="Task ID must be a positive integer"):
            app.delete(0)
    
    @patch('todo.pymysql.connect')
    def test_delete_invalid_task_id_negative(self, mock_connect):
        """Test deleting with negative task_id raises ValueError."""
        # Setup mock
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.open = True
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="Task ID must be a positive integer"):
            app.delete(-1)
    
    @patch('todo.pymysql.connect')
    def test_delete_invalid_task_id_none(self, mock_connect):
        """Test deleting with None task_id raises ValueError."""
        # Setup mock
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.open = True
        
        app = TodoApp()
        
        with pytest.raises(ValueError, match="Task ID must be a positive integer"):
            app.delete(None)
    
    @patch('todo.pymysql.connect')
    def test_delete_database_error_rollback(self, mock_connect):
        """Test that database errors trigger rollback."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task exists
        mock_cursor.fetchone.return_value = {'id': 1}
        
        # Simulate database error during delete
        mock_cursor.execute.side_effect = [None, Exception("Database error")]
        
        app = TodoApp()
        
        with pytest.raises(Exception, match="Failed to delete task"):
            app.delete(1)
        
        # Verify rollback was called
        mock_connection.rollback.assert_called_once()
    
    @patch('todo.pymysql.connect')
    def test_delete_convenience_function(self, mock_connect):
        """Test the delete() method with auto-close."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Mock task exists
        mock_cursor.fetchone.return_value = {'id': 5}
        
        # Test using TodoApp with immediate close
        app = TodoApp()
        result = app.delete(5)
        app.close()
        
        # Assertions
        assert result is True
        
        # Verify connection was closed
        mock_connection.close.assert_called_once()


class TestTodoDeleteIntegration:
    """Integration tests for delete() with real database."""
    
    @pytest.fixture(autouse=True)
    def setup_and_cleanup(self):
        """Setup and cleanup for each test."""
        if not is_integration_tests_enabled():
            pytest.skip("Integration tests disabled")
        
        # Setup
        db_config = get_test_db_config()
        setup_test_table(db_config)
        
        yield
        
        # Cleanup
        cleanup_test_data(db_config)
    
    def test_delete_task_integration(self):
        """Integration test: Delete a task from the database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add a task
            app.add("Task to delete", "test")
            
            # Get the task ID
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Task to delete",))
            task = cursor.fetchone()
            task_id = task['id']
            cursor.close()
            connection.close()
            
            # Delete the task
            result = app.delete(task_id)
            assert result is True
            
            # Verify task is deleted
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM ToDoData WHERE id = %s", (task_id,))
            deleted_task = cursor.fetchone()
            cursor.close()
            connection.close()
            
            assert deleted_task is None
            
        finally:
            app.close()
    
    def test_delete_nonexistent_task_integration(self):
        """Integration test: Deleting non-existent task raises ValueError."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Try to delete a task that doesn't exist
            with pytest.raises(ValueError, match="Task with ID 99999 not found"):
                app.delete(99999)
        finally:
            app.close()
    
    def test_delete_multiple_tasks_integration(self):
        """Integration test: Delete multiple tasks."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)

        try:
            # Add multiple tasks
            app.add("Delete test task 1", "delete_test")
            app.add("Delete test task 2", "delete_test")
            app.add("Delete test task 3", "delete_test")

            # Get task IDs for current user only
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE type = %s AND userid = USER() ORDER BY id", ("delete_test",))
            tasks = cursor.fetchall()
            task_ids = [task['id'] for task in tasks]
            cursor.close()
            connection.close()

            assert len(task_ids) == 3

            # Delete first and third task
            app.delete(task_ids[0])
            app.delete(task_ids[2])

            # Verify only second task remains for current user
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE type = %s AND userid = USER()", ("delete_test",))
            remaining_tasks = cursor.fetchall()
            cursor.close()
            connection.close()

            assert len(remaining_tasks) == 1
            assert remaining_tasks[0]['id'] == task_ids[1]

        finally:
            app.close()
    
    def test_delete_completed_task_integration(self):
        """Integration test: Delete a completed task."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add a task and mark it as done
            app.add("Completed task", "test")
            
            # Get the task ID
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Completed task",))
            task = cursor.fetchone()
            task_id = task['id']
            cursor.close()
            connection.close()
            
            # Mark task as done
            app.update(task_id, mark_done=True)
            
            # Delete the completed task
            result = app.delete(task_id)
            assert result is True
            
            # Verify task is deleted
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM ToDoData WHERE id = %s", (task_id,))
            deleted_task = cursor.fetchone()
            cursor.close()
            connection.close()
            
            assert deleted_task is None
            
        finally:
            app.close()
    
    def test_delete_convenience_function_integration(self):
        """Integration test: Test delete() method with TodoApp."""
        db_config = get_test_db_config()
        
        # Add a task using TodoApp
        app = TodoApp(**db_config)
        try:
            app.add("Task for convenience delete", "test")
            
            # Get the task ID
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT id FROM ToDoData WHERE item = %s", ("Task for convenience delete",))
            task = cursor.fetchone()
            task_id = task['id']
            cursor.close()
            connection.close()
            
            # Delete using TodoApp method
            result = app.delete(task_id)
            assert result is True
            
            # Verify task is deleted
            connection = pymysql.connect(**db_config, cursorclass=pymysql.cursors.DictCursor)
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM ToDoData WHERE id = %s", (task_id,))
            deleted_task = cursor.fetchone()
            cursor.close()
            connection.close()
            
            assert deleted_task is None
        finally:
            app.close()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
