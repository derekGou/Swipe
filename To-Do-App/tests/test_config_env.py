# Test Configuration for To-Do Application
# Reads settings from .env file

import os
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    
    # Look for .env file in the parent directory (To-Do-App/)
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(env_path)
    
    TEST_DB_CONFIG = {
        'host': os.getenv('MYSQL_HOST', 'localhost'),
        'user': os.getenv('MYSQL_USER', 'root'),
        'password': os.getenv('MYSQL_PASSWORD', ''),
        'database': os.getenv('MYSQL_DATABASE', 'todoapp_test')
    }
    
    # Convert string to boolean
    RUN_DATABASE_TESTS = os.getenv('RUN_DATABASE_TESTS', 'false').lower() in ('true', '1', 'yes', 'on')
    
except ImportError:
    # Fallback if python-dotenv is not available
    print("Warning: python-dotenv not installed. Using default configuration.")
    TEST_DB_CONFIG = {
        'host': 'riku.shoshin.uwaterloo.ca',
        'user': 'a5karmal',
        'password': '',
        'database': 'se101_a5karmal'
    }
    RUN_DATABASE_TESTS = True
