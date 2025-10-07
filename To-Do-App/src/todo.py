"""
To-Do Application with MySQL Backend
===================================

This module provides functions to manage a to-do list with MySQL database persistence.
"""

import pymysql
import os
from pathlib import Path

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
