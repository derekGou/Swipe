"""
Test suite for the To-Do application
===================================

Tests for the add() function with MySQL backend.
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


class TestTodoAdd:
    """Test cases for the add() function."""
    
    @patch('todo.pymysql.connect')
    def test_add_task_basic(self, mock_connect):
        """Test adding a basic task without due date."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Create TodoApp instance
        app = TodoApp()
        
        # Test adding a task
        result = app.add("Buy groceries", "personal")
        
        # Assertions
        assert result is True
        mock_cursor.execute.assert_called_once()
        mock_connection.commit.assert_called_once()
        mock_cursor.close.assert_called_once()
        
        # Check the SQL query was called with correct parameters
        call_args = mock_cursor.execute.call_args
        query = call_args[0][0]
        values = call_args[0][1]
        
        assert "INSERT INTO ToDoData" in query
        assert values[0] == "Buy groceries"  # item
        assert values[1] == "personal"       # type
        assert isinstance(values[2], datetime)  # started
        assert values[3] is None             # due_date
        assert values[4] is None             # done
    
    @patch('todo.pymysql.connect')
    def test_add_task_with_due_date(self, mock_connect):
        """Test adding a task with due date."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Create TodoApp instance
        app = TodoApp()
        
        # Test adding a task with due date
        due_date = datetime(2025, 10, 1, 10, 0, 0)
        result = app.add("Complete assignment", "work", due_date)
        
        # Assertions
        assert result is True
        mock_cursor.execute.assert_called_once()
        
        # Check the values passed to the query
        call_args = mock_cursor.execute.call_args
        values = call_args[0][1]
        
        assert values[0] == "Complete assignment"
        assert values[1] == "work"
        assert values[3] == due_date  # due_date
    
    @patch('todo.pymysql.connect')
    def test_add_task_empty_item(self, mock_connect):
        """Test adding a task with empty item raises ValueError."""
        # Setup mock
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.open = True
        
        app = TodoApp()
        
        # Test empty item
        with pytest.raises(ValueError, match="Item description cannot be empty"):
            app.add("", "personal")
        
        # Test whitespace-only item
        with pytest.raises(ValueError, match="Item description cannot be empty"):
            app.add("   ", "personal")
    
    @patch('todo.pymysql.connect')
    def test_add_task_empty_type(self, mock_connect):
        """Test adding a task with empty type raises ValueError."""
        # Setup mock
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.open = True
        
        app = TodoApp()
        
        # Test empty type
        with pytest.raises(ValueError, match="Task type cannot be empty"):
            app.add("Valid item", "")
        
        # Test whitespace-only type
        with pytest.raises(ValueError, match="Task type cannot be empty"):
            app.add("Valid item", "   ")
    
    @patch('todo.pymysql.connect')
    def test_add_task_trims_whitespace(self, mock_connect):
        """Test that item and type are trimmed of whitespace."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        app = TodoApp()
        
        # Test with extra whitespace
        result = app.add("  Buy groceries  ", "  personal  ")
        
        # Check that values were trimmed
        call_args = mock_cursor.execute.call_args
        values = call_args[0][1]
        
        assert values[0] == "Buy groceries"  # trimmed item
        assert values[1] == "personal"       # trimmed type
    
    @patch('todo.pymysql.connect')
    def test_add_task_database_error(self, mock_connect):
        """Test handling of database errors during add."""
        # Setup mock to raise exception
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        mock_cursor.execute.side_effect = Exception("Database error")
        
        app = TodoApp()
        
        # Test that database error is properly handled
        with pytest.raises(Exception, match="Failed to add task"):
            app.add("Test item", "test")
        
        # Verify rollback was called
        mock_connection.rollback.assert_called_once()
    
    @patch('todo.pymysql.connect')
    def test_add_convenience_function(self, mock_connect):
        """Test the add() method with auto-close."""
        # Setup mock
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_connection.open = True
        
        # Test using TodoApp with immediate close
        app = TodoApp()
        result = app.add("Test task", "test")
        app.close()
        
        # Verify it worked
        assert result is True
        mock_cursor.execute.assert_called_once()
        mock_connection.commit.assert_called_once()
        
        # Verify connection was closed
        mock_connection.close.assert_called_once()


class TestTodoAppConnection:
    """Test cases for TodoApp database connection management."""
    
    @patch('todo.pymysql.connect')
    def test_connection_initialization(self, mock_connect):
        """Test that connection is established on initialization."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        app = TodoApp(host='testhost', database='testdb', user='testuser', password='testpass')
        
        # Just verify it was called with the right basic parameters
        mock_connect.assert_called_once()
        call_kwargs = mock_connect.call_args[1]
        assert call_kwargs['host'] == 'testhost'
        assert call_kwargs['database'] == 'testdb'
        assert call_kwargs['user'] == 'testuser'
        assert call_kwargs['password'] == 'testpass'
    
    @patch('todo.pymysql.connect')
    def test_connection_failure(self, mock_connect):
        """Test handling of connection failure."""
        mock_connect.side_effect = Exception("Connection failed")
        
        with pytest.raises(Exception, match="Failed to connect to database"):
            TodoApp()
    
    @patch('todo.pymysql.connect')
    def test_close_connection(self, mock_connect):
        """Test closing the database connection."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        app = TodoApp()
        app.close()
        
        mock_connection.close.assert_called_once()
        assert app.connection is None


@pytest.mark.skipif(not is_integration_tests_enabled(), reason="Integration tests disabled in config")
class TestTodoAddIntegration:
    """Integration tests for the add() function using real MySQL database."""
    
    @classmethod
    def setup_class(cls):
        """Set up test table before running integration tests."""
        try:
            setup_test_table()
            db_config = get_test_db_config()
            print(f"Test table set up successfully in database '{db_config['database']}'")
        except Exception as e:
            pytest.skip(f"Could not set up test table: {e}")
    
    @classmethod
    def teardown_class(cls):
        """Clean up test data after integration tests."""
        try:
            cleanup_test_data()
            db_config = get_test_db_config()
            print(f"Test data cleaned up from '{db_config['database']}'")
        except Exception as e:
            print(f"Could not clean up test data: {e}")
    
    def setup_method(self):
        """Clean up test data before each test."""
        try:
            cleanup_test_data()
        except Exception as e:
            pytest.skip(f"Could not clean test data: {e}")
    
    def test_add_task_real_database(self):
        """Test adding a task to real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add a task
            result = app.add("Test task", "test")
            assert result is True
            
            # Verify it was actually added to the database
            connection = pymysql.connect(**db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM ToDoData WHERE item = %s", ("Test task",))
            rows = cursor.fetchall()
            
            assert len(rows) == 1
            assert rows[0][2] == "Test task"  # item column (userid is now at index 1)
            assert rows[0][3] == "test"       # type column
            assert rows[0][4] is not None     # started column
            assert rows[0][5] is None         # due column (None)
            assert rows[0][6] is None         # done column (None)
            
            cursor.close()
            connection.close()
            
        finally:
            app.close()
    
    def test_add_task_with_due_date_real_database(self):
        """Test adding a task with due date to real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            due_date = datetime(2025, 12, 25, 10, 0, 0)
            result = app.add("Christmas shopping", "personal", due_date)
            assert result is True
            
            # Verify in database
            connection = pymysql.connect(**db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM ToDoData WHERE item = %s", ("Christmas shopping",))
            rows = cursor.fetchall()
            
            assert len(rows) == 1
            assert rows[0][2] == "Christmas shopping"  # item column (userid is now at index 1)
            assert rows[0][3] == "personal"
            assert rows[0][5] == due_date  # due date matches
            
            cursor.close()
            connection.close()
            
        finally:
            app.close()
    
    def test_add_multiple_tasks_real_database(self):
        """Test adding multiple tasks to real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Add multiple tasks
            tasks = [
                ("Test task 1", "work"),
                ("Test task 2", "personal"),
                ("Test task 3", "urgent")
            ]
            
            for item, task_type in tasks:
                result = app.add(item, task_type)
                assert result is True
            
            # Verify all tasks were added
            connection = pymysql.connect(**db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM ToDoData WHERE item LIKE %s", ("Test task%",))
            row = cursor.fetchone()
            count = row[0] if row else 0
            assert count == 3
            
            # Verify specific tasks
            cursor.execute("SELECT item, type FROM ToDoData WHERE item LIKE %s ORDER BY item", ("Test task%",))
            rows = cursor.fetchall()
            
            expected = sorted(tasks)
            actual = [(row[0], row[1]) for row in rows]
            assert actual == expected
            
            cursor.close()
            connection.close()
            
        finally:
            app.close()
    
    def test_add_convenience_function_real_database(self):
        """Test the add() method with real database using TodoApp."""
        db_config = get_test_db_config()
        
        # Use TodoApp to add task
        app = TodoApp(**db_config)
        try:
            result = app.add("Convenience test", "test")
            assert result is True
            
            # Verify in database
            connection = pymysql.connect(**db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM ToDoData WHERE item = %s", ("Convenience test",))
            rows = cursor.fetchall()
            
            assert len(rows) == 1
            assert rows[0][2] == "Convenience test"  # item column (userid is now at index 1)
            assert rows[0][3] == "test"
            
            cursor.close()
            connection.close()
        finally:
            app.close()
    
    def test_add_validation_real_database(self):
        """Test input validation with real database."""
        db_config = get_test_db_config()
        app = TodoApp(**db_config)
        
        try:
            # Test empty item
            with pytest.raises(ValueError, match="Item description cannot be empty"):
                app.add("", "test")
            
            # Test empty type
            with pytest.raises(ValueError, match="Task type cannot be empty"):
                app.add("Valid item", "")
            
            # Verify no invalid data was added
            connection = pymysql.connect(**db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM ToDoData WHERE item = %s OR type = %s", ("", ""))
            row = cursor.fetchone()
            count = row[0] if row else 0
            assert count == 0
            
            cursor.close()
            connection.close()
            
        finally:
            app.close()


if __name__ == "__main__":
    # Run both unit tests and integration tests
    pytest.main([__file__, "-v", "-k", "not Integration"])  # Run unit tests first
    print("\n" + "="*50)
    print("Running Integration Tests (requires MySQL)")
    print("="*50)
    pytest.main([__file__, "-v", "-k", "Integration"])  # Then run integration tests
