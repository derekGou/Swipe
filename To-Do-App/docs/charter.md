# To-Do App Project Charter

## Project Overview

This project involves developing a web-accessible To-Do application that allows users to manage their daily tasks through a local web interface. The application will provide core task management functionality with database persistence and user-specific task isolation.

## Project Objectives

- Create a functional To-Do application with web interface
- Implement core CRUD operations for task management
- Establish database integration with user-specific task isolation
- Develop a local web server using Python Flask framework
- Create comprehensive test coverage for all functionality
- Follow collaborative development practices with proper branching and code review

## Core Requirements

### Functional Requirements

The application must implement the following core functions:

1. **add()** - Add new tasks to the user's To-Do list
2. **update()** - Modify existing tasks in the list
3. **delete()** - Remove tasks from the list
4. **next()** - Retrieve the next task in the queue
5. **today()** - Display tasks scheduled for today
6. **tomorrow()** - Display tasks scheduled for tomorrow

### Technical Requirements

- **Database Integration**: All task operations must persist to a database
- **User Isolation**: Tasks must be user-specific using userid filtering
- **Web Interface**: Local web server implementation using Python Flask
- **Security**: Basic user identification through database server login
- **SQL Implementation**: Proper userid filtering in all database queries

### Database Schema Requirements

- Task table must include userid field for user isolation
- All queries must include userid filtering: `SELECT ... AND userid = '...'`
- Support for task scheduling (today/tomorrow functionality)

## Development Approach

### Technology Stack

- **Backend**: Python with Flask web framework
- **Database**: SQL database with userid-based task isolation
- **Frontend**: Web interface accessible through local server
- **Testing**: Comprehensive test suite for all functions

### Development Process

1. **Issue and Branch Management**: Create main issue and branch for the project
2. **Function Development**: Each team member develops one core function in separate subbranches
3. **Testing**: Dedicated team member creates test cases for each function
4. **Code Review**: Third team member reviews and approves merge requests
5. **Integration**: Merge all approved functions into main To-Do-App branch
6. **Final Review**: Submit merge request to `d3feng` for final approval

### Quality Assurance

- Individual function testing with dedicated test cases
- Code review process for all changes
- Iterative improvement based on review feedback
- Comprehensive test plan documentation

## Success Criteria

- ✅ All six core functions (add, update, delete, next, today, tomorrow) implemented and tested
- ✅ Web interface accessible through local Flask server
- ✅ Database integration with MySQL persistence
- ✅ All code changes properly reviewed and approved
- ✅ Test coverage for all functionality (113 tests, 100% pass rate)
- ✅ Comprehensive documentation completed
- 🔄 Final merge to main branch and instructor approval pending

## Project Timeline

- ✅ Phase 1: Project setup and branching structure (Completed)
- ✅ Phase 2: Individual function development and testing (Completed)
- ✅ Phase 3: Code review and integration (Completed)
- ✅ Phase 4: Web interface implementation (Completed)
- 🔄 Phase 5: Final testing and merge request submission (In Progress)

## Team Responsibilities

- **Developers**: Implement assigned functions with proper documentation
- **Testers**: Create comprehensive test cases for each function
- **Reviewers**: Review code quality and approve merge requests

## Deliverables

- Functional To-Do application with web interface
- Complete source code with proper documentation
- Comprehensive test suite
- Project documentation (charter, requirements, test plan, test report)
- Database schema and implementation
- Final merge request with instructor approval
