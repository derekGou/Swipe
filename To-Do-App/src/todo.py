"""
To-Do Application with MySQL Backend
===================================

This module provides functions to manage a to-do list with MySQL database persistence.
"""

import pymysql
import os
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    
    # Look for .env file in the parent directory (To-Do-App/)
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(env_path)
except ImportError:
    # Continue without dotenv if not available
    pass


class TodoApp:
    """Main TodoApp class for managing tasks with MySQL backend."""
    
    def __init__(self, host=None, database=None, user=None, password=None):
        """
        Initialize TodoApp with database connection.
        
        Args:
            host (str): MySQL server host (defaults to env MYSQL_HOST)
            database (str): Database name (defaults to env MYSQL_DATABASE)
            user (str): MySQL username (defaults to env MYSQL_USER)
            password (str): MySQL password (defaults to env MYSQL_PASSWORD)
        """
        # Use environment variables with fallbacks
        self.host = host or os.getenv('MYSQL_HOST', '')
        self.database = database or os.getenv('MYSQL_DATABASE', '')
        self.user = user or os.getenv('MYSQL_USER', '')
        self.password = password or os.getenv('MYSQL_PASSWORD', '')

        if not (self.host and self.database and self.user and self.password):
            raise ValueError("Database configuration is incomplete. Please set MYSQL_HOST, MYSQL_DATABASE, and MYSQL_USER environment variables.")

        self.connection = None
        self._connect()
    
    def _connect(self):
        """Establish database connection."""
        try:
            self.connection = pymysql.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                cursorclass=pymysql.cursors.DictCursor
            )
        except Exception as e:
            raise Exception(f"Failed to connect to database: {e}")
    
    def _ensure_connection(self):
        """Ensure the database connection is active."""
        if not self.connection or not self.connection.open:
            self._connect()

    def close(self):
        """Close the database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None

    def add(self, item: str, task_type: str, due_date: Optional[datetime] = None) -> bool:
        """
        Add a new task to the to-do list.
        
        Args:
            item (str): Description of the task
            task_type (str): Type/category of the task
            due_date (datetime, optional): Due date for the task
            
        Returns:
            bool: True if task was added successfully, False otherwise
        """
        if not item or not item.strip():
            raise ValueError("Item description cannot be empty")
        
        if not task_type or not task_type.strip():
            raise ValueError("Task type cannot be empty")
        
        self._ensure_connection()
        
        try:
            cursor = self.connection.cursor()
            
            # Insert new task with userid from database session
            query = """
            INSERT INTO ToDoData (userid, item, type, started, due, done)
            VALUES (USER(), %s, %s, %s, %s, %s)
            """
            
            started = datetime.now()
            values = (item.strip(), task_type.strip(), started, due_date, None)
            
            cursor.execute(query, values)
            self.connection.commit()
            
            cursor.close()
            return True
            
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            raise Exception(f"Failed to add task: {e}")

    def next(self) -> Optional[Dict[str, Any]]:
        """
        Get the next most important task from the to-do list.
        
        Priority algorithm:
        1. Overdue tasks (due date passed) - ordered by oldest due date first
        2. Tasks with upcoming due dates - ordered by earliest due date first  
        3. Tasks without due dates - ordered by oldest started date first
        4. Excludes completed tasks (done != NULL)
        
        Returns:
            dict: Dictionary containing task details (id, item, type, started, due, done)
                 or None if no pending tasks found
        """
        self._ensure_connection()
        
        try:
            cursor = self.connection.cursor()
            
            # Query for next most important task for current user
            # Priority: overdue tasks first, then tasks with due dates, then oldest tasks
            query = """
            SELECT id, item, type, started, due, done
            FROM ToDoData
            WHERE done IS NULL AND userid = USER()
            ORDER BY
                CASE
                    WHEN due IS NOT NULL AND due <= NOW() THEN 0  -- Overdue tasks first
                    WHEN due IS NOT NULL THEN 1                   -- Tasks with future due dates
                    ELSE 2                                         -- Tasks without due dates last
                END,
                CASE
                    WHEN due IS NOT NULL THEN due                 -- Order by due date
                    ELSE started                                   -- Then by started date
                END
            LIMIT 1
            """
            
            cursor.execute(query)
            row = cursor.fetchone()
            
            cursor.close()
            
            return dict(row) if row else None
            
        except Exception as e:
            raise Exception(f"Failed to get next task: {e}")

    def update(self, task_id: int, item: Optional[str] = None, task_type: Optional[str] = None, 
               due_date: Optional[datetime] = None, mark_done: Optional[bool] = None) -> bool:
        """
        Update an existing task in the to-do list.
        
        Args:
            task_id (int): ID of the task to update
            item (str, optional): New description for the task
            task_type (str, optional): New type/category for the task
            due_date (datetime, optional): New due date for the task
            mark_done (bool, optional): True to mark as done, False to mark as not done
            
        Returns:
            bool: True if task was updated successfully
            
        Raises:
            ValueError: If task_id is invalid, task not found, or validation fails
        """
        # Validate task_id
        if task_id is None or not isinstance(task_id, int) or task_id <= 0:
            raise ValueError("Task ID must be a positive integer")
        
        # Check that at least one field is provided
        if item is None and task_type is None and due_date is None and mark_done is None:
            raise ValueError("At least one field must be provided for update")
        
        # Validate item if provided
        if item is not None and (not item or not item.strip()):
            raise ValueError("Item description cannot be empty")
        
        # Validate task_type if provided
        if task_type is not None and (not task_type or not task_type.strip()):
            raise ValueError("Task type cannot be empty")
        
        self._ensure_connection()
        
        try:
            cursor = self.connection.cursor()
            
            # Check if task exists for current user
            cursor.execute("SELECT id FROM ToDoData WHERE id = %s AND userid = USER()", (task_id,))
            if not cursor.fetchone():
                raise ValueError(f"Task with ID {task_id} not found")
            
            # Build dynamic UPDATE query based on provided fields
            update_fields = []
            values = []
            
            if item is not None:
                update_fields.append("item = %s")
                values.append(item.strip())
            
            if task_type is not None:
                update_fields.append("type = %s")
                values.append(task_type.strip())
            
            if due_date is not None:
                update_fields.append("due = %s")
                values.append(due_date)
            
            if mark_done is not None:
                if mark_done:
                    update_fields.append("done = %s")
                    values.append(datetime.now())
                else:
                    update_fields.append("done = %s")
                    values.append(None)
            
            # Add task_id to values
            values.append(task_id)
            
            # Execute update - ensure userid check for security
            query = f"UPDATE ToDoData SET {', '.join(update_fields)} WHERE id = %s AND userid = USER()"
            cursor.execute(query, values)
            self.connection.commit()
            
            cursor.close()
            return True
            
        except ValueError:
            # Re-raise validation errors
            raise
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            raise Exception(f"Failed to update task: {e}")

    
    def delete(self, task_id: int) -> bool:
        """
        Delete a task from the to-do list.
        
        Args:
            task_id (int): ID of the task to delete
            
        Returns:
            bool: True if task was deleted successfully, False otherwise
            
        Raises:
            ValueError: If task_id is invalid or task not found
            Exception: If database operation fails
        """
        if task_id is None or task_id <= 0:
            raise ValueError("Task ID must be a positive integer")
        
        self._ensure_connection()
        
        try:
            cursor = self.connection.cursor()
            
            # Check if task exists for current user
            cursor.execute("SELECT id FROM ToDoData WHERE id = %s AND userid = USER()", (task_id,))
            if not cursor.fetchone():
                cursor.close()
                raise ValueError(f"Task with ID {task_id} not found")

            # Delete the task (already verified it belongs to current user)
            query = "DELETE FROM ToDoData WHERE id = %s AND userid = USER()"
            cursor.execute(query, (task_id,))
            self.connection.commit()
            
            cursor.close()
            return True
            
        except ValueError:
            # Re-raise validation errors as-is
            raise
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            raise Exception(f"Failed to delete task: {e}")

    def today(self) -> list:
        """
        Get all incomplete tasks due today for the current user.
        
        Returns:
            list: List of dictionaries containing task details (id, item, type, started, due, done)
                  Returns empty list if no tasks are due today
        """
        self._ensure_connection()
        
        try:
            cursor = self.connection.cursor()
            
            # Query for tasks due today (any time during current date) for current user
            # Filters: incomplete tasks (done IS NULL), due date is today, current user's tasks
            query = """
            SELECT id, item, type, started, due, done
            FROM ToDoData
            WHERE done IS NULL
              AND DATE(due) = CURDATE()
              AND userid = USER()
            ORDER BY due ASC
            """
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            cursor.close()
            
            # Convert rows to list of dictionaries
            return [dict(row) for row in rows] if rows else []
            
        except Exception as e:
            raise Exception(f"Failed to get today's tasks: {e}")


    def tomorrow(self) -> list:
        """
        Get all incomplete tasks due tomorrow for the current user.
        
        Returns:
            list: List of dictionaries containing task details (id, item, type, started, due, done)
                  Returns empty list if no tasks are due tomorrow
        """
        self._ensure_connection()
        
        try:
            cursor = self.connection.cursor()
            
            # Query for tasks due tomorrow (any time during next calendar day) for current user
            # Filters: incomplete tasks (done IS NULL), due date is tomorrow, current user's tasks
            query = """
            SELECT id, item, type, started, due, done
            FROM ToDoData
            WHERE done IS NULL
              AND DATE(due) = CURDATE() + INTERVAL 1 DAY
              AND userid = USER()
            ORDER BY due ASC
            """
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            cursor.close()
            
            # Convert rows to list of dictionaries
            return [dict(row) for row in rows] if rows else []
            
        except Exception as e:
            raise Exception(f"Failed to get tomorrow's tasks: {e}")
