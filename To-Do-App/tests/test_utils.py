"""
Test utilities for To-Do Application
===================================

Shared utilities and helpers for both unit and integration tests.
"""

import pytest
import pymysql
from typing import Dict, Any

# Import test configuration
try:
    from test_config_env import TEST_DB_CONFIG, RUN_DATABASE_TESTS
except ImportError:
    # Fallback config if test_config_env.py doesn't exist
    TEST_DB_CONFIG = {
        'host': 'localhost',
        'user': 'root',
        'password': '',
        'database': 'todoapp_test'
    }
    RUN_DATABASE_TESTS = False


def get_test_db_config() -> Dict[str, Any]:
    """Get the test database configuration."""
    return TEST_DB_CONFIG.copy()


def is_integration_tests_enabled() -> bool:
    """Check if integration tests are enabled."""
    return RUN_DATABASE_TESTS


def setup_test_table(db_config: Dict[str, Any] = None) -> None:
    """Set up the ToDoData table for testing."""
    if db_config is None:
        db_config = get_test_db_config()
    
    connection = pymysql.connect(**db_config)
    cursor = connection.cursor()
    
    # Create the ToDoData table if it doesn't exist
    create_table_query = """
    CREATE TABLE IF NOT EXISTS ToDoData (
        id INT AUTO_INCREMENT PRIMARY KEY,
        item VARCHAR(255) NOT NULL,
        type VARCHAR(255) NOT NULL,
        started DATETIME NOT NULL,
        due DATETIME,
        done DATETIME,
        INDEX idx_done (done),
        INDEX idx_due_started (due, started)
    )
    """
    cursor.execute(create_table_query)
    connection.commit()
    cursor.close()
    connection.close()


def cleanup_test_data(db_config: Dict[str, Any] = None, pattern: str = None) -> None:
    """Clean up test data from the database."""
    if db_config is None:
        db_config = get_test_db_config()
    
    connection = pymysql.connect(**db_config)
    cursor = connection.cursor()
    
    if pattern:
        # Clean up specific pattern
        cursor.execute(f"DELETE FROM ToDoData WHERE item LIKE %s", (pattern,))
    else:
        # Clean up common test patterns
        test_patterns = [
            "Test task%",
            "Task %",  # Catches "Task 1", "Task 2", etc.
            "%test%",
            "Christmas shopping",
            "Convenience%",
            "Incomplete task%",
            "Completed task%",
            "Overdue task%",
            "Future task%",
            "Morning task%",
            "Afternoon task%",
            "Tomorrow%",
            "Structure test%",
            "Delete test task%"
        ]
        for pattern in test_patterns:
            cursor.execute("DELETE FROM ToDoData WHERE item LIKE %s", (pattern,))
    
    connection.commit()
    cursor.close()
    connection.close()


def test_mysql_connection(db_config: Dict[str, Any] = None) -> None:
    """Test if MySQL connection is working."""
    if db_config is None:
        db_config = get_test_db_config()
    
    try:
        connection = pymysql.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password']
        )
        connection.close()
        # If we get here, connection was successful
        assert True  # This will always pass if no exception is raised
    except Exception as e:
        pytest.fail(f"MySQL connection failed: {e}")
