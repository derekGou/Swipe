# Test Plan - Gesture Slide (Swipe) Project

**Document Version:** 1.0
**Date:** December 17, 2025
**Project:** Gesture-Controlled PDF Presentation System

---

## 1. Overview

### 1.1 Project Description
Gesture Slide is a web-based presentation tool that enables users to control PDF presentations using hand gestures detected via webcam. The system uses a dual-model machine learning architecture with TensorFlow.js for browser-based gesture recognition.

### 1.2 Testing Objectives
- Achieve comprehensive test coverage for core business logic
- Validate gesture recognition pipeline and keypoint extraction
- Ensure model loading and switching functionality
- Provide automated test suite with execution proof

### 1.3 Coverage Goals
- **Frontend Core Logic:** ≥70% (lib/, hooks/)
- **Frontend Components:** ≥60% (components/)
- **Python Utilities:** ≥40% (utils.py, config.py)
- **Total Test Count:** ≥100 automated tests

---

## 2. Test Strategy

### 2.1 Frontend Testing
- **Framework:** Vitest 4.0.16 with React Testing Library
- **Environment:** happy-dom (lightweight DOM simulation)
- **Coverage:** V8 provider

### 2.2 Python Testing
- **Framework:** pytest 8.4.2
- **Coverage:** pytest-cov with coverage.py

### 2.3 Mocking Strategy
Comprehensive mocks for:
- TensorFlow.js (`loadLayersModel`, `tensor3d`)
- MediaPipe (`HandLandmarker`, `PoseLandmarker`)
- Browser APIs (`BroadcastChannel`, `getUserMedia`, Canvas)

---

## 3. Test Suites

### Frontend Tests (80+ tests)

#### Unit Tests (46 tests)
**lib/keypoints.test.ts** (28 tests - 100% coverage)
- Keypoint extraction (144 features)
- Motion calculation (horizontal, vertical, total)
- Gesture motion validation

**lib/utils.test.ts** (7 tests - 100% coverage)
- className utility function (cn)
- Tailwind CSS class merging

**hooks/useGestureRecognition.test.ts** (11 passing tests - 60% coverage)
- Model loading (navigation + zoomed)
- Frame processing
- Gesture detection and smoothing
- State reset

#### Component Tests (30+ tests)
**components/GestureCamera.test.tsx** (10 tests)
- Camera initialization and lifecycle
- MediaPipe integration
- Gesture detection pipeline
- Error handling

**components/PDFViewer.test.tsx** (9 tests)
- PDF loading and rendering
- Page navigation
- Zoom controls
- Error handling

**components/ui/button.test.tsx** (14 tests)
- Button variants and sizes
- Click handling
- Disabled state
- Custom styling

#### Integration Tests (7 tests)
**integration/presenter-page.test.tsx** (7 tests)
- GestureCamera + PDFViewer integration
- Gesture-based navigation
- State synchronization
- Page boundary handling

### Python Tests (40+ tests)

#### Unit Tests (26 tests)
**unit/test_utils.py** (12 tests - utils.py 43%, config.py 100%)
- Keypoint extraction from MediaPipe results
- Landmark processing (pose, hands)
- Configuration validation

**unit/test_config.py** (14 tests - config.py 100%)
- Configuration constants validation
- Gesture class definitions
- ARM_POSE_INDICES validation
- SEQUENCE_LENGTH validation

#### Integration Tests (14 tests)
**integration/test_gesture_pipeline.py** (14 tests)
- Complete gesture recognition pipeline
- Keypoint extraction to sequence building
- Motion detection across sequences
- Model input format validation

---

## 4. Coverage Exclusions

**Frontend:**
- `app/**` - UI/layout pages
- `components/ui/**` - Third-party UI components

**Python:**
- `train_*.py` - Training scripts
- `collect_*.py` - Data collection CLI tools
- `recognize_*.py` - Recognition CLI tools

---

## 5. Test Execution

**Frontend:**
```bash
cd Project/frontend
npm run test:coverage
```

**Python:**
```bash
cd Project/model
pytest --cov=. --cov-report=html
```

---

## 6. Success Criteria

✅ **120+ total tests** (80+ frontend + 40+ Python)
✅ **100% pass rate** for active tests
✅ **Core logic coverage** meets targets
✅ **Component & integration tests** included
✅ **Automated execution** via npm/pytest
✅ **Comprehensive documentation**

---

**Status:** ✅ Complete
**Last Updated:** December 17, 2025
