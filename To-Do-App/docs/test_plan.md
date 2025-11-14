# To-Do Application - Test Plan

## Document Information

**Project:** To-Do Application with MySQL Backend
**Version:** 1.0
**Date:** November 11, 2024
**Status:** Final

---

## 1. Introduction

### 1.1 Purpose
This test plan outlines the comprehensive testing strategy for the To-Do Application. It defines the testing approach, scope, resources, schedule, and deliverables to ensure the application meets all functional and technical requirements.

### 1.2 Scope
The test plan covers all core functionality of the To-Do Application including:
- Task management operations (add, update, delete)
- Task retrieval operations (next, today, tomorrow)
- Database persistence and integrity
- User isolation and security
- Error handling and validation
- Integration with MySQL backend

### 1.3 Test Objectives
- Verify all functional requirements are implemented correctly
- Ensure database operations persist data accurately
- Validate input validation and error handling
- Confirm user isolation prevents data leakage
- Test both unit-level and integration-level functionality
- Achieve comprehensive code coverage (>90%)

---

## 2. Test Strategy

### 2.1 Testing Levels

#### Unit Testing
- **Purpose:** Test individual functions in isolation
- **Approach:** Mock database connections using `unittest.mock`
- **Tools:** pytest, unittest.mock
- **Coverage:** All public methods in TodoApp class

#### Integration Testing
- **Purpose:** Test functions with real database connections
- **Approach:** Use test database with setup/teardown procedures
- **Tools:** pytest, pymysql, test utilities
- **Coverage:** End-to-end functionality with MySQL backend

### 2.2 Test Types

1. **Functional Testing**
   - Verify each function performs its intended purpose
   - Test with valid inputs and expected outputs
   - Validate all core requirements

2. **Negative Testing**
   - Test with invalid inputs
   - Verify proper error handling
   - Check boundary conditions

3. **Data Validation Testing**
   - Verify input sanitization (trimming whitespace)
   - Test empty and null input handling
   - Validate data type requirements

4. **Database Testing**
   - Verify data persistence
   - Test transaction management (commit/rollback)
   - Validate database constraints
   - Test connection management

5. **Security Testing**
   - Verify user isolation (userid filtering)
   - Test SQL injection prevention (prepared statements)
   - Validate unauthorized access prevention

### 2.3 Test Environment

#### Development Environment
- **OS:** macOS, Windows, Linux
- **Python:** 3.8+
- **Database:** MySQL 5.7+ or MariaDB 10.3+
- **Dependencies:** pymysql, python-dotenv, pytest

#### Test Database
- **Name:** `todoapp_test`
- **Schema:** Same as production with test data
- **Isolation:** Separate from development/production
- **Reset:** Clean before each test run

---

## 3. Test Scope

### 3.1 Functions to Test

#### 3.1.1 add(item, task_type, due_date=None)
**Test Cases:**
- TC-ADD-001: Add task with valid item and type
- TC-ADD-002: Add task with valid item, type, and due date
- TC-ADD-003: Add task with empty item (expect error)
- TC-ADD-004: Add task with empty type (expect error)
- TC-ADD-005: Add task with whitespace-only item (expect error)
- TC-ADD-006: Add task with whitespace-only type (expect error)
- TC-ADD-007: Verify whitespace is trimmed from inputs
- TC-ADD-008: Verify task is persisted to database
- TC-ADD-009: Test database error handling
- TC-ADD-010: Verify started timestamp is set

#### 3.1.2 update(task_id, item=None, task_type=None, due_date=None, mark_done=None)
**Test Cases:**
- TC-UPD-001: Update task item description
- TC-UPD-002: Update task type
- TC-UPD-003: Update task due date
- TC-UPD-004: Mark task as done (set done timestamp)
- TC-UPD-005: Mark task as not done (clear done timestamp)
- TC-UPD-006: Update multiple fields simultaneously
- TC-UPD-007: Update with invalid task_id (expect error)
- TC-UPD-008: Update with no fields provided (expect error)
- TC-UPD-009: Update with empty item (expect error)
- TC-UPD-010: Update with empty type (expect error)
- TC-UPD-011: Update non-existent task (expect error)
- TC-UPD-012: Verify whitespace trimming
- TC-UPD-013: Test database error handling
- TC-UPD-014: Verify updates persist to database

#### 3.1.3 delete(task_id)
**Test Cases:**
- TC-DEL-001: Delete existing task
- TC-DEL-002: Delete with invalid task_id (zero, negative, None)
- TC-DEL-003: Delete non-existent task (expect error)
- TC-DEL-004: Verify task is removed from database
- TC-DEL-005: Delete completed task
- TC-DEL-006: Delete multiple tasks sequentially
- TC-DEL-007: Test database error handling
- TC-DEL-008: Verify transaction rollback on error

#### 3.1.4 next()
**Test Cases:**
- TC-NXT-001: Get next task when tasks exist
- TC-NXT-002: Get next task when no tasks exist (return None)
- TC-NXT-003: Verify overdue tasks have highest priority
- TC-NXT-004: Verify tasks with due dates prioritized over no due date
- TC-NXT-005: Verify oldest overdue task returned first
- TC-NXT-006: Verify earliest due date returned first
- TC-NXT-007: Verify completed tasks are excluded
- TC-NXT-008: Verify oldest started task returned when no due dates
- TC-NXT-009: Test priority ordering algorithm
- TC-NXT-010: Test database error handling
- TC-NXT-011: Verify return value is dictionary with correct keys

#### 3.1.5 today()
**Test Cases:**
- TC-TDY-001: Get tasks due today (any time)
- TC-TDY-002: Verify tasks due at different times today are included
- TC-TDY-003: Verify tasks due yesterday are excluded
- TC-TDY-004: Verify tasks due tomorrow are excluded
- TC-TDY-005: Verify completed tasks are excluded
- TC-TDY-006: Verify tasks without due dates are excluded
- TC-TDY-007: Verify empty list returned when no tasks due today
- TC-TDY-008: Verify tasks ordered by due time
- TC-TDY-009: Test database error handling
- TC-TDY-010: Verify user isolation (only current user's tasks)

#### 3.1.6 tomorrow()
**Test Cases:**
- TC-TMR-001: Get tasks due tomorrow (any time)
- TC-TMR-002: Verify tasks due at different times tomorrow are included
- TC-TMR-003: Verify tasks due today are excluded
- TC-TMR-004: Verify tasks due day after tomorrow are excluded
- TC-TMR-005: Verify completed tasks are excluded
- TC-TMR-006: Verify tasks without due dates are excluded
- TC-TMR-007: Verify empty list returned when no tasks due tomorrow
- TC-TMR-008: Verify tasks ordered by due time
- TC-TMR-009: Test database error handling
- TC-TMR-010: Verify user isolation (only current user's tasks)

### 3.2 Cross-Functional Test Cases

#### Database Connection Management
- TC-CONN-001: Test connection initialization
- TC-CONN-002: Test connection failure handling
- TC-CONN-003: Test connection reuse across operations
- TC-CONN-004: Test connection close
- TC-CONN-005: Test connection reconnection when closed

#### Transaction Management
- TC-TXN-001: Verify commit on successful operations
- TC-TXN-002: Verify rollback on database errors
- TC-TXN-003: Test atomic operations

#### User Isolation (Future Implementation)
- TC-USER-001: Verify userid is captured from database session
- TC-USER-002: Verify queries filter by userid
- TC-USER-003: Verify users cannot access other users' tasks
- TC-USER-004: Test multiple users with same task names

---

## 4. Test Cases

### 4.1 Test Case Template

Each test case follows this structure:

```
Test Case ID: TC-XXX-NNN
Function: [function_name]
Description: [Brief description]
Type: [Unit/Integration]
Prerequisites: [Setup requirements]
Test Steps:
  1. [Step 1]
  2. [Step 2]
  ...
Expected Result: [Expected outcome]
Actual Result: [To be filled during execution]
Status: [Pass/Fail/Blocked]
```

### 4.2 Test Data

#### Valid Test Data
- Task items: "Buy groceries", "Complete assignment", "Team meeting"
- Task types: "personal", "work", "urgent", "test"
- Due dates: Various datetime values (past, present, future)

#### Invalid Test Data
- Empty strings: "", "   " (whitespace only)
- Invalid IDs: 0, -1, None, 99999 (non-existent)
- Invalid types: Wrong data types for parameters

### 4.3 Test Execution Order

1. **Database Setup** (Before all tests)
   - Create test database
   - Create ToDoData table
   - Verify schema

2. **Unit Tests** (Isolated, with mocks)
   - Connection management tests
   - Individual function tests with mocked database
   - Error handling tests

3. **Integration Tests** (With real database)
   - Setup test table before each test class
   - Cleanup test data after each test
   - Execute function tests with real database
   - Verify data persistence

4. **Teardown** (After all tests)
   - Optional: Drop test database
   - Close all connections

---

## 5. Test Deliverables

### 5.1 Test Code
- **Location:** `/tests/` directory
- **Files:**
  - `test_add.py` - Tests for add() function
  - `test_update.py` - Tests for update() function
  - `test_delete.py` - Tests for delete() function
  - `test_next.py` - Tests for next() function
  - `test_todo.py` - General TodoApp tests
  - `test_utils.py` - Test utilities and helpers
  - `test_config_env.py` - Test configuration

### 5.2 Test Reports
- Test execution summary
- Pass/fail statistics
- Coverage report
- Defect report
- Test metrics

### 5.3 Documentation
- Test plan (this document)
- Test report (test_report.md)
- Requirements traceability matrix
- Known issues and limitations

---

## 6. Test Execution

### 6.1 Running Tests

#### Run All Tests
```bash
pytest tests/ -v
```

#### Run Unit Tests Only
```bash
pytest tests/ -v -k "not Integration"
```

#### Run Integration Tests Only
```bash
pytest tests/ -v -k "Integration"
```

#### Run Specific Test File
```bash
pytest tests/test_add.py -v
```

#### Run with Coverage
```bash
pytest tests/ --cov=src --cov-report=html -v
```

### 6.2 Test Configuration

Tests require configuration in `tests/test_config_env.py`:

```python
TEST_DB_CONFIG = {
    'host': 'localhost',
    'user': 'test_user',
    'password': 'test_password',
    'database': 'todoapp_test'
}

RUN_DATABASE_TESTS = True  # Enable/disable integration tests
```

### 6.3 Prerequisites

1. MySQL server running
2. Test database created
3. Test user with appropriate permissions
4. Python dependencies installed (`pip install -r requirements.txt`)
5. Environment variables configured (if using .env)

---

## 7. Entry and Exit Criteria

### 7.1 Entry Criteria
- All code development completed for the function
- Code passes basic syntax checks
- Development environment set up correctly
- Test database available and configured
- Test cases written and reviewed

### 7.2 Exit Criteria
- All planned test cases executed
- 90%+ test coverage achieved
- All critical and high-priority defects resolved
- All tests passing (or known failures documented)
- Test report completed and reviewed
- Code review approved

---

## 8. Test Metrics

### 8.1 Metrics to Track

1. **Test Coverage**
   - Line coverage percentage
   - Branch coverage percentage
   - Function coverage percentage
   - Target: >90% coverage

2. **Test Results**
   - Total test cases
   - Tests passed
   - Tests failed
   - Tests blocked/skipped
   - Pass rate percentage

3. **Defect Metrics**
   - Total defects found
   - Defects by severity
   - Defects by function
   - Defect resolution rate

4. **Execution Metrics**
   - Test execution time
   - Tests per function
   - Retest cycles needed

---

## 9. Risk Assessment

### 9.1 Testing Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Database unavailable during testing | High | Low | Use mock testing as fallback |
| Test data corruption | Medium | Low | Automated cleanup procedures |
| Incomplete test coverage | High | Medium | Code review and coverage reports |
| Environment configuration issues | Medium | Medium | Detailed setup documentation |
| Time constraints | Medium | Medium | Prioritize critical test cases |

### 9.2 Product Risks

| Risk | Impact | Probability | Testing Strategy |
|------|--------|-------------|------------------|
| Data loss from database errors | High | Low | Test transaction rollback thoroughly |
| SQL injection vulnerabilities | High | Low | Verify prepared statements used |
| User data leakage | High | Medium | Test user isolation extensively |
| Performance degradation | Medium | Medium | Test with large datasets |
| Concurrent access issues | Medium | Low | Test with multiple connections |

---

## 10. Tools and Technologies

### 10.1 Testing Frameworks
- **pytest:** Primary test framework
- **unittest.mock:** Mocking framework for unit tests
- **pytest-cov:** Code coverage plugin

### 10.2 Database Tools
- **pymysql:** Python MySQL database connector
- **MySQL Workbench:** Database management and inspection

### 10.3 Development Tools
- **VS Code:** IDE for development and testing
- **Git:** Version control
- **GitHub:** Repository and collaboration

### 10.4 Additional Tools
- **python-dotenv:** Environment variable management
- **Virtual environment:** Isolated Python environment

---

## 11. Responsibilities

### 11.1 Test Team Roles

| Role | Responsibilities |
|------|------------------|
| Test Lead | Overall test planning and coordination |
| Test Engineers | Write and execute test cases |
| Developers | Fix defects, support testing |
| Code Reviewers | Review test code and results |

### 11.2 Function Assignments

Each team member is responsible for:
1. Developing one core function
2. Creating test cases for a different function
3. Reviewing merge requests for a third function

This ensures separation of duties and thorough review.

---

## 12. Schedule

### 12.1 Test Phases

| Phase | Duration | Activities |
|-------|----------|------------|
| Test Planning | 1 day | Write test plan, define test cases |
| Test Environment Setup | 1 day | Configure database, install dependencies |
| Unit Test Development | 2-3 days | Write unit tests for all functions |
| Integration Test Development | 2-3 days | Write integration tests |
| Test Execution | 1-2 days | Run all tests, document results |
| Defect Resolution | 2-3 days | Fix issues, retest |
| Test Reporting | 1 day | Create test report, metrics |

### 12.2 Milestones

- ✅ Test plan approved
- ✅ Test environment ready
- ✅ Unit tests complete (59 tests)
- ✅ Integration tests complete (43 tests)
- ✅ All tests passing (102/102 - 100%)
- ✅ Test report finalized
- 🔄 Code review approved
- 🔄 Final merge to main branch

---

## 13. Test Data Management

### 13.1 Test Data Strategy
- Use synthetic test data (no real user data)
- Generate test data programmatically in tests
- Clean up test data after each test
- Use unique identifiers to avoid conflicts

### 13.2 Test Database Management
```sql
-- Create test database
CREATE DATABASE IF NOT EXISTS todoapp_test;

-- Create test user
CREATE USER 'test_user'@'localhost' IDENTIFIED BY 'test_password';
GRANT ALL PRIVILEGES ON todoapp_test.* TO 'test_user'@'localhost';
FLUSH PRIVILEGES;

-- Create table structure
USE todoapp_test;
CREATE TABLE IF NOT EXISTS ToDoData (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item VARCHAR(255) NOT NULL,
    type VARCHAR(255) NOT NULL,
    started DATETIME NOT NULL,
    due DATETIME,
    done DATETIME,
    INDEX idx_done (done),
    INDEX idx_due_started (due, started)
);
```

---

## 14. Assumptions and Dependencies

### 14.1 Assumptions
- MySQL server is available and accessible
- Python 3.8+ is installed
- Required Python packages can be installed
- Network connectivity is stable
- Test environment mirrors production configuration

### 14.2 Dependencies
- MySQL database server
- Python with required packages (pymysql, pytest, python-dotenv)
- Test database configured with appropriate permissions
- Development environment properly set up

---

## 15. Appendix

### 15.1 Test Configuration Example

**File: tests/test_config_env.py**
```python
# Test database configuration
TEST_DB_CONFIG = {
    'host': 'localhost',
    'user': 'test_user',
    'password': 'test_password',
    'database': 'todoapp_test'
}

# Enable/disable integration tests
RUN_DATABASE_TESTS = True
```

### 15.2 Running Specific Test Categories

```bash
# Run only add() tests
pytest tests/test_add.py -v

# Run only update() tests  
pytest tests/test_update.py -v

# Run only delete() tests
pytest tests/test_delete.py -v

# Run only next() tests
pytest tests/test_next.py -v

# Run with detailed output
pytest tests/ -vv

# Run with coverage and HTML report
pytest tests/ --cov=src --cov-report=html --cov-report=term -v
```

### 15.3 Troubleshooting

**Common Issues:**

1. **Database connection fails:**
   - Verify MySQL is running
   - Check credentials in test_config_env.py
   - Ensure test database exists

2. **Integration tests skipped:**
   - Check RUN_DATABASE_TESTS flag
   - Verify test database is accessible

3. **Import errors:**
   - Install requirements: `pip install -r requirements.txt`
   - Verify Python path configuration

4. **Test failures:**
   - Check test database is clean
   - Review error messages for details
   - Verify code matches requirements

### 15.4 Web Interface Testing

**Manual Verification Completed:**

The Flask web interface has been implemented and verified with the following manual tests:

1. **Navigation Testing:**
   - ✅ All navigation links functional
   - ✅ Responsive design working across screen sizes
   - ✅ Flash messages displaying correctly

2. **Function Accessibility:**
   - ✅ Add task form working (POST to /add)
   - ✅ Update task form working (GET /update/<id>, POST /update/<id>)
   - ✅ Delete task working (POST /delete/<id>)
   - ✅ Next task display working (GET /next)
   - ✅ Today tasks display working (GET /today)
   - ✅ Tomorrow tasks display working (GET /tomorrow)

3. **Error Handling:**
   - ✅ Database errors display user-friendly messages
   - ✅ Invalid IDs handled gracefully
   - ✅ Error page template working

4. **Server Testing:**
   - Flask development server running at http://127.0.0.1:5000
   - All routes responding correctly
   - Database integration functioning

**Note:** Web interface testing was performed manually. Future enhancements could include automated browser testing with Selenium or Playwright.

---

## 16. Approval

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Instructor | d3feng | | |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2024-11-11 | Team 22 | Initial test plan created |
