"""
Database Setup Script for To-Do Application
==========================================

This script helps set up the MySQL database and table for the To-Do application.
Run this before using the application for the first time.
"""

import os
import pymysql
from pymysql import Error
from dotenv import load_dotenv

def setup_database(host: str, user: str, password: str, database_name: str):
    """
    Set up the database and table for the To-Do application.
    
    Args:
        host (str): MySQL server host
        user (str): MySQL username
        password (str): MySQL password
        database_name (str): Name of the database to create
    """
    connection = None
    cursor = None
    try:
        # Connect to MySQL server (without specifying database)
        connection = pymysql.connect(
            host=host,
            user=user,
            password=password,
        )
        
        cursor = connection.cursor()
        
        # Switch to the database
        cursor.execute(f"USE {database_name}")
        
        # Create the ToDoData table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS ToDoData (
            id INT AUTO_INCREMENT PRIMARY KEY,
            userid VARCHAR(255) NOT NULL,
            item VARCHAR(255) NOT NULL,
            type VARCHAR(255) NOT NULL,
            started DATETIME NOT NULL,
            due DATETIME,
            done DATETIME,
            INDEX idx_userid_done (userid, done),
            INDEX idx_userid_due_started (userid, due, started)
        )
        """
        
        cursor.execute(create_table_query)
        print("Table 'ToDoData' created successfully (or already exists)")
        
        # Verify the table structure
        cursor.execute("DESCRIBE ToDoData")
        columns = cursor.fetchall()
        
        print("\nTable structure:")
        for column in columns:
            print(f"  {column[0]}: {column[1]} {column[2] if column[2] else ''}")
        
        connection.commit()
        print(f"\nDatabase setup completed successfully!")
        
    except Error as e:
        print(f"Error setting up database: {e}")
        
    finally:
        if connection:
            if 'cursor' in locals() and cursor is not None:
                try:
                    cursor.close()
                except Exception:
                    pass
            connection.close()

if __name__ == "__main__":
    # Load .env file (if present) and read environment variables
    load_dotenv()

    print("Setting up To-Do Application Database...")

    # Read configuration from environment with sensible defaults
    host = os.getenv("MYSQL_HOST", "")
    user = os.getenv("MYSQL_USER", "")
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "")

    if not (host and user and password and database):
        print("Please ensure MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, and MYSQL_DATABASE are set in the environment or .env file.")
        exit(1)

    print(f"Using database configuration: host={host}, user={user}, database={database}")

    # Setup database
    setup_database(host, user, password, database)

    print("\nSetup complete! You can now use the To-Do application.")
