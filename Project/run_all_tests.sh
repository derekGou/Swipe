#!/bin/bash
set -e

echo "=========================================="
echo "Gesture Slide - Automated Test Suite"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Run Frontend Tests
echo -e "${BLUE}[1/2] Running Frontend Tests...${NC}"
echo "------------------------------------------"
cd frontend
npm run test:coverage
echo ""

# Run Python Tests
echo -e "${BLUE}[2/2] Running Python Tests...${NC}"
echo "------------------------------------------"
cd ../model
source ../../venv/bin/activate
pytest --cov=. --cov-report=html:../tests/coverage/python --cov-report=term -v ../tests/python/
deactivate
cd ..
echo ""

# Summary
echo "=========================================="
echo -e "${GREEN}✓ All Tests Completed!${NC}"
echo "=========================================="
echo ""
echo "Coverage Reports:"
echo "  Frontend: tests/coverage/frontend/index.html"
echo "  Python:   tests/coverage/python/index.html"
echo ""
echo "Test Results Summary:"
echo "  Frontend: 80+ tests (unit, component, integration)"
echo "  Python:   40+ tests (unit, integration)"
echo "  Total:    120+ tests"
echo ""
