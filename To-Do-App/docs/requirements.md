# To-Do Application - Function Requirements

## Overview
This document specifies the requirements for the To-Do Application functions. The application uses a MySQL database backend to persist task data, and all changes to the To-Do list must be reflected in the database immediately.

## Database Schema

### ToDoData Table
```sql
CREATE TABLE ToDoData (
    id INT AUTO_INCREMENT PRIMARY KEY,
    userid VARCHAR(255) NOT NULL,
    item VARCHAR(255) NOT NULL,
    type VARCHAR(255) NOT NULL,
    started DATETIME NOT NULL,
    due DATETIME,
    done DATETIME,
    INDEX idx_userid_done (userid, done),
    INDEX idx_userid_due_started (userid, due, started)
);
```

### User Authentication
For the current implementation, the `userid` will be obtained from the database server's currently logged-in user (e.g., `USER()` or `CURRENT_USER()` in MySQL). This provides basic user isolation without implementing full authentication infrastructure, suitable for development and single-user deployments.

**Note:** This security model is temporary. When transitioning to a web-accessible version, proper authentication and authorization mechanisms must be implemented.

---

## Function Requirements

### 1. add(item, task_type, due_date=None)

**Purpose:** Add a new task to the user's to-do list.

**Parameters:**
- `item` (string, required): Description of the task to be completed
- `task_type` (string, required): Category or type of the task (e.g., "work", "personal", "urgent")
- `due_date` (datetime, optional): Due date and time for the task completion

**Returns:**
- `bool`: `True` if the task was successfully added, `False` otherwise

**Behavior:**
1. Validate that `item` is not empty or whitespace-only
2. Validate that `task_type` is not empty or whitespace-only
3. Trim leading/trailing whitespace from `item` and `task_type`
4. Retrieve the current `userid` from the database session (using `USER()` or equivalent)
5. Set `started` to the current timestamp
6. Set `done` to `NULL` (task is not completed)
7. Insert the new task into the `ToDoData` table
8. Commit the transaction to persist changes

**Error Handling:**
- Raise `ValueError` if `item` is empty or whitespace-only
- Raise `ValueError` if `task_type` is empty or whitespace-only
- Raise `Exception` with descriptive message if database operation fails
- Rollback transaction on database errors

**SQL Query Pattern:**
```sql
INSERT INTO ToDoData (userid, item, type, started, due, done)
VALUES (USER(), %s, %s, NOW(), %s, NULL)
```

**Database Constraints:**
- All fields except `due` and `done` must be non-NULL
- `id` is auto-incremented
- Changes are committed immediately

---

### 2. update(task_id, item=None, task_type=None, due_date=None, mark_done=None)

**Purpose:** Update an existing task in the user's to-do list.

**Parameters:**
- `task_id` (int, required): Unique identifier of the task to update
- `item` (string, optional): New description for the task
- `task_type` (string, optional): New category/type for the task
- `due_date` (datetime, optional): New due date for the task
- `mark_done` (bool, optional): 
  - `True` to mark task as completed (sets `done` to current timestamp)
  - `False` to mark task as incomplete (sets `done` to `NULL`)
  - `None` to leave completion status unchanged

**Returns:**
- `bool`: `True` if the task was successfully updated

**Behavior:**
1. Validate that `task_id` is a positive integer
2. Validate that at least one update field is provided
3. If `item` is provided, validate it's not empty/whitespace and trim it
4. If `task_type` is provided, validate it's not empty/whitespace and trim it
5. Verify the task exists and belongs to the current user
6. Build dynamic UPDATE query for only the provided fields
7. If `mark_done` is `True`, set `done` to current timestamp
8. If `mark_done` is `False`, set `done` to `NULL`
9. Execute the update query
10. Commit the transaction

**Error Handling:**
- Raise `ValueError` if `task_id` is not a positive integer
- Raise `ValueError` if no update fields are provided
- Raise `ValueError` if `item` or `task_type` are empty/whitespace when provided
- Raise `ValueError` if task with given `task_id` doesn't exist or doesn't belong to user
- Raise `Exception` with descriptive message if database operation fails
- Rollback transaction on database errors

**SQL Query Pattern:**
```sql
UPDATE ToDoData 
SET [field1 = %s, field2 = %s, ...]
WHERE id = %s AND userid = USER()
```

**User Isolation:**
- Query must include `userid = USER()` in the WHERE clause
- This ensures users can only update their own tasks

---

### 3. delete(task_id)

**Purpose:** Permanently remove a task from the user's to-do list.

**Parameters:**
- `task_id` (int, required): Unique identifier of the task to delete

**Returns:**
- `bool`: `True` if the task was successfully deleted

**Behavior:**
1. Validate that `task_id` is a positive integer
2. Verify the task exists and belongs to the current user
3. Delete the task from the database
4. Commit the transaction

**Error Handling:**
- Raise `ValueError` if `task_id` is not a positive integer
- Raise `ValueError` if task with given `task_id` doesn't exist or doesn't belong to user
- Raise `Exception` with descriptive message if database operation fails
- Rollback transaction on database errors

**SQL Query Pattern:**
```sql
DELETE FROM ToDoData 
WHERE id = %s AND userid = USER()
```

**User Isolation:**
- Query must include `userid = USER()` in the WHERE clause
- This ensures users can only delete their own tasks
- If no rows are affected, the task either doesn't exist or doesn't belong to the user

**Notes:**
- This is a hard delete (permanent removal from database)
- Consider implementing soft delete (setting a `deleted` flag) for future requirements
- No confirmation prompt at the function level; calling code is responsible for confirmation

---

### 4. next()

**Purpose:** Retrieve the next most important task for the user to work on.

**Parameters:** None

**Returns:**
- `dict` or `None`: Dictionary containing task details if a pending task exists, `None` otherwise
  - Dictionary keys: `id`, `item`, `type`, `started`, `due`, `done`

**Behavior:**
1. Query for incomplete tasks (`done IS NULL`) belonging to the current user
2. Order tasks by priority:
   - **Priority 1 (Highest):** Overdue tasks (due date has passed) - oldest due date first
   - **Priority 2:** Tasks with future due dates - earliest due date first
   - **Priority 3 (Lowest):** Tasks without due dates - oldest started date first
3. Return the first (highest priority) task
4. Return `None` if no pending tasks exist

**Error Handling:**
- Raise `Exception` with descriptive message if database operation fails

**SQL Query Pattern:**
```sql
SELECT id, item, type, started, due, done
FROM ToDoData 
WHERE done IS NULL AND userid = USER()
ORDER BY 
    CASE 
        WHEN due IS NOT NULL AND due <= NOW() THEN 0  -- Overdue
        WHEN due IS NOT NULL THEN 1                   -- Future due date
        ELSE 2                                         -- No due date
    END,
    CASE 
        WHEN due IS NOT NULL THEN due    -- Order by due date
        ELSE started                      -- Order by started date
    END
LIMIT 1
```

**User Isolation:**
- Query must filter by `userid = USER()` to return only the current user's tasks

**Priority Algorithm Notes:**
- Overdue tasks are highest priority to encourage timely completion
- Among overdue tasks, oldest due dates are prioritized
- Tasks with due dates are prioritized over those without
- For tasks without due dates, oldest tasks are prioritized (FIFO approach)

---

### 5. today()

**Purpose:** Retrieve all tasks due today for the current user.

**Parameters:** None

**Returns:**
- `list` of `dict`: List of dictionaries, each containing task details
  - Dictionary keys: `id`, `item`, `type`, `started`, `due`, `done`
  - Returns empty list if no tasks are due today

**Behavior:**
1. Query for tasks where due date falls within today (current date, any time)
2. Filter to only incomplete tasks (`done IS NULL`)
3. Filter to only current user's tasks
4. Order results by due time (earliest first)
5. Return all matching tasks as a list of dictionaries

**Error Handling:**
- Raise `Exception` with descriptive message if database operation fails

**SQL Query Pattern:**
```sql
SELECT id, item, type, started, due, done
FROM ToDoData 
WHERE userid = USER()
  AND done IS NULL
  AND DATE(due) = CURDATE()
ORDER BY due ASC
```

**User Isolation:**
- Query must filter by `userid = USER()`

**Date Comparison:**
- Use `DATE(due) = CURDATE()` to match any time during today
- This ignores the time component of the due datetime

**Notes:**
- Includes all incomplete tasks due today, regardless of specific time
- Tasks without a due date are excluded
- Completed tasks (done IS NOT NULL) are excluded
- Results are ordered by due time for prioritization

---

### 6. tomorrow()

**Purpose:** Retrieve all tasks due tomorrow for the current user.

**Parameters:** None

**Returns:**
- `list` of `dict`: List of dictionaries, each containing task details
  - Dictionary keys: `id`, `item`, `type`, `started`, `due`, `done`
  - Returns empty list if no tasks are due tomorrow

**Behavior:**
1. Query for tasks where due date falls within tomorrow (next calendar day, any time)
2. Filter to only incomplete tasks (`done IS NULL`)
3. Filter to only current user's tasks
4. Order results by due time (earliest first)
5. Return all matching tasks as a list of dictionaries

**Error Handling:**
- Raise `Exception` with descriptive message if database operation fails

**SQL Query Pattern:**
```sql
SELECT id, item, type, started, due, done
FROM ToDoData 
WHERE userid = USER()
  AND done IS NULL
  AND DATE(due) = CURDATE() + INTERVAL 1 DAY
ORDER BY due ASC
```

**User Isolation:**
- Query must filter by `userid = USER()`

**Date Comparison:**
- Use `DATE(due) = CURDATE() + INTERVAL 1 DAY` to match tomorrow
- This ignores the time component of the due datetime

**Notes:**
- Includes all incomplete tasks due tomorrow, regardless of specific time
- Tasks without a due date are excluded
- Completed tasks (done IS NOT NULL) are excluded
- Results are ordered by due time for prioritization
- Useful for planning ahead and avoiding tomorrow's overdue tasks

---

## Common Requirements for All Functions

### Database Connection Management
- All functions must use the TodoApp's connection management
- Connection should be validated/reestablished if necessary (`_ensure_connection()`)
- Cursor should be properly closed after use
- Connection should remain open for reuse unless explicitly closed

### Transaction Management
- All write operations (INSERT, UPDATE, DELETE) must be committed immediately
- Failed operations must trigger rollback
- Each function should handle transactions atomically

### User Isolation
- All queries must filter by `userid = USER()` or equivalent
- This ensures users can only access their own tasks
- Prevents data leakage between users
- Temporary solution until proper authentication is implemented

### Security Considerations
**Current Implementation (Temporary):**
- Userid is derived from database server login credentials
- Suitable for single-user or development environments
- Limited security: requires trusted network and host access controls

**Web Interface (IMPLEMENTED):**
- ✅ Flask web interface with responsive design
- ✅ All 6 functions accessible via web routes
- ✅ Form-based task creation and updates
- ✅ Navigation bar for easy access
- ✅ Flash messages for user feedback
- ✅ Error handling and user-friendly error pages
- ✅ Prepared statements for SQL injection prevention

**Future Security Requirements:**
- Implement proper user authentication (login/logout)
- Use session-based or token-based authentication
- Store hashed passwords
- Implement authorization checks
- Add CSRF protection

### Input Validation
- All string inputs must be trimmed of leading/trailing whitespace
- Empty strings (or whitespace-only) should be rejected where appropriate
- Positive integers should be validated for ID fields
- Datetime objects should be validated for date fields

### Error Handling Standards
- Use `ValueError` for input validation errors
- Use `Exception` with descriptive messages for database errors
- Always include context in error messages
- Preserve original exception information when re-raising

### Return Value Standards
- Boolean functions return `True` on success, raise exceptions on failure
- Query functions return `None` when no results found
- List functions return empty list `[]` when no results found
- Dictionary results use consistent keys matching database column names

### Performance Considerations
- Use appropriate indexes on `userid`, `done`, `due`, and `started` columns
- Composite index on `(userid, done)` for filtering incomplete tasks
- Composite index on `(userid, due, started)` for priority queries
- LIMIT queries where only one result is needed
- Reuse database connections across multiple operations

---

## Testing Requirements

Each function must have:
1. **Unit tests** with mocked database connections
2. **Integration tests** with real database
3. **Edge case tests** for boundary conditions
4. **Error handling tests** for invalid inputs
5. **User isolation tests** to verify data separation

Test coverage should include:
- Valid inputs with expected behavior
- Invalid inputs with proper error handling
- Empty/null/whitespace inputs
- Database connection failures
- Transaction rollback scenarios
- Multiple users accessing their own data
- Attempts to access other users' data (should fail)

---

## Database Migration Notes

### Adding userid Column
When updating existing databases, run this migration:

```sql
-- Add userid column (allow NULL temporarily for migration)
ALTER TABLE ToDoData 
ADD COLUMN userid VARCHAR(255) NULL 
AFTER id;

-- Populate existing records with a default userid or current user
UPDATE ToDoData 
SET userid = 'default_user'  -- Or use USER() if single user
WHERE userid IS NULL;

-- Make userid required
ALTER TABLE ToDoData 
MODIFY COLUMN userid VARCHAR(255) NOT NULL;

-- Add indexes for performance
CREATE INDEX idx_userid_done ON ToDoData(userid, done);
CREATE INDEX idx_userid_due_started ON ToDoData(userid, due, started);
```

### Backward Compatibility
- Functions should check if `userid` column exists before using it
- Provide configuration option to enable/disable user isolation
- Document migration path for existing deployments

---

## Implementation Status

### ✅ Completed Features
- **Core Functions**: All 6 functions (add, update, delete, next, today, tomorrow) implemented and tested
- **Database Integration**: MySQL persistence with proper error handling
- **Web Interface**: Flask application with responsive design and all functions accessible
- **Testing**: 102 tests (59 unit, 43 integration) with 93% code coverage
- **Documentation**: Comprehensive requirements, test plan, test report, and web documentation

### 🔄 Future Enhancements

Potential additions for future versions:
1. **User Authentication**: Login/logout with session management
2. **Recurring tasks**: Support for tasks that repeat
3. **Task priorities**: Explicit priority field (high/medium/low)
4. **Task categories/tags**: Multiple tags per task
5. **Subtasks**: Hierarchical task relationships
6. **Task sharing**: Collaborate on tasks with other users
7. **Task history**: Audit log of changes
8. **Soft delete**: Mark tasks as deleted instead of removing them
9. **Task search**: Full-text search across tasks
10. **Advanced filtering**: Filter by type, date range, status
11. **Bulk operations**: Update/delete multiple tasks at once
12. **Task reminders**: Notifications for upcoming/overdue tasks
13. **Task completion notes**: Add notes when marking tasks complete

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2024-11-11 | Team 22 | Initial requirements with userid support |
