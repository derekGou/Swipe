# Swipe - Domain Model

## Document Information
**Project Name:** Swipe
**Version:** 1.0
**Last Updated:** 2025-11-18
**Purpose:** Define the conceptual domain model for the Swipe gesture-controlled presentation system

---

## Table of Contents
1. [Introduction](#introduction)
2. [Domain Model Overview](#domain-model-overview)
3. [Entities and Attributes](#entities-and-attributes)
4. [Relationships](#relationships)
5. [Entity-Relationship Diagram](#entity-relationship-diagram)
6. [Detailed Entity Descriptions](#detailed-entity-descriptions)
7. [Business Rules](#business-rules)
8. [Data Constraints](#data-constraints)

---

## Introduction

This domain model represents the conceptual structure of the Swipe system. It identifies:
- **Entities** (Nouns): Key objects/classes in the system
- **Attributes** (Properties/Adjectives): Characteristics of each entity
- **Relationships** (Verbs): How entities interact with each other

The domain model focuses on **what** the system manages, not **how** it's implemented.

---

## Domain Model Overview

### Core Domain Concepts

**Swipe** is a gesture recognition platform that enables presenters to control slides using hand gestures detected through a webcam. The system involves:

1. **Users** who create and deliver **Presentations**
2. **Presentation Sessions** that capture and process **Gestures**
3. **Machine Learning Models** that recognize gestures from **Hand Landmarks**
4. **Audience Members** who view synchronized presentations
5. **Settings and Preferences** that personalize the experience

---

## Entities and Attributes

### 1. User (Presenter)
**Description:** An individual who uses Swipe to deliver presentations

**Attributes:**
- `userId` (UUID): Unique identifier
- `email` (String): Email address (unique)
- `displayName` (String): Name shown to audience
- `passwordHash` (String): Encrypted password
- `accountType` (Enum): Free, Premium, Enterprise
- `emailVerified` (Boolean): Email verification status
- `createdAt` (DateTime): Account creation timestamp
- `lastLoginAt` (DateTime): Last login timestamp
- `totalPresentations` (Integer): Number of presentations delivered
- `gestureAccuracy` (Float): Average gesture recognition accuracy

---

### 2. Presentation
**Description:** A slide deck uploaded by a user

**Attributes:**
- `presentationId` (UUID): Unique identifier
- `title` (String): Presentation name
- `fileName` (String): Original file name
- `fileType` (Enum): PDF, PPTX, GSLIDES, KEYNOTE
- `fileSize` (Integer): Size in bytes
- `slideCount` (Integer): Number of slides
- `thumbnailUrl` (String): URL to preview image
- `uploadedAt` (DateTime): Upload timestamp
- `lastModifiedAt` (DateTime): Last modification time
- `tags` (Array<String>): User-defined tags for organization
- `isPublic` (Boolean): Whether shareable publicly
- `viewCount` (Integer): Number of times presented

---

### 3. PresentationSession
**Description:** A live instance of a presentation being delivered

**Attributes:**
- `sessionId` (UUID): Unique identifier
- `shareableLink` (String): URL for audience to join
- `startTime` (DateTime): When session started
- `endTime` (DateTime): When session ended (null if active)
- `currentSlideIndex` (Integer): Currently displayed slide (0-based)
- `zoomLevel` (Float): Current zoom level (1.0 = normal)
- `gestureRecognitionEnabled` (Boolean): Whether gestures are active
- `isPaused` (Boolean): Whether gesture detection is paused
- `cameraEnabled` (Boolean): Whether webcam is active
- `recordingEnabled` (Boolean): Whether session is being recorded
- `totalGesturesDetected` (Integer): Count of gestures in this session
- `averageConfidence` (Float): Average gesture confidence score
- `durationSeconds` (Integer): Total presentation duration

---

### 4. Slide
**Description:** Individual page within a presentation

**Attributes:**
- `slideId` (UUID): Unique identifier
- `slideNumber` (Integer): Position in presentation (1-based)
- `imageUrl` (String): Rendered slide image URL
- `thumbnailUrl` (String): Small preview image URL
- `width` (Integer): Slide width in pixels
- `height` (Integer): Slide height in pixels
- `speakerNotes` (String): Notes for presenter (if available)
- `transitionDuration` (Integer): Slide transition time in ms

---

### 5. Gesture
**Description:** A recognized hand motion that triggers an action

**Attributes:**
- `gestureId` (UUID): Unique identifier (per detection)
- `gestureType` (Enum): SWIPE_LEFT, SWIPE_RIGHT, ZOOM_IN, ZOOM_OUT, POINT, PAN, CUSTOM, NONE
- `confidence` (Float): Recognition confidence (0.0 - 1.0)
- `detectedAt` (DateTime): Timestamp of detection
- `handUsed` (Enum): LEFT, RIGHT, BOTH
- `durationMs` (Integer): Time taken to perform gesture
- `actionTriggered` (String): Action that was executed (e.g., "next_slide")
- `wasSuccessful` (Boolean): Whether action completed successfully

---

### 6. GestureDefinition
**Description:** Template defining a type of gesture and its characteristics

**Attributes:**
- `definitionId` (UUID): Unique identifier
- `name` (String): Gesture name (e.g., "Swipe Right")
- `type` (Enum): MOVING, STATIC
- `description` (String): How to perform the gesture
- `requiredHands` (Enum): ONE, TWO, EITHER
- `isSystem` (Boolean): Built-in (true) vs custom (false)
- `thresholdDistance` (Float): Minimum distance for detection
- `thresholdVelocity` (Float): Minimum speed for moving gestures
- `frameSequenceLength` (Integer): Number of frames to analyze (default: 30)
- `iconUrl` (String): Visual representation
- `tutorialVideoUrl` (String): Demonstration video

---

### 7. CustomGesture
**Description:** User-defined gesture created through training

**Attributes:**
- `customGestureId` (UUID): Unique identifier
- `name` (String): User-given name
- `description` (String): Purpose/use case
- `sampleCount` (Integer): Number of training samples
- `modelPath` (String): Path to trained mini-model
- `accuracy` (Float): Training accuracy
- `isActive` (Boolean): Whether currently enabled
- `createdAt` (DateTime): Creation timestamp
- `lastUsedAt` (DateTime): Last time gesture was detected
- `usageCount` (Integer): How many times detected
- `mappedAction` (String): Action to execute when detected

---

### 8. CameraFeed
**Description:** Webcam video stream used for gesture detection

**Attributes:**
- `feedId` (UUID): Unique identifier
- `deviceId` (String): Camera hardware identifier
- `resolution` (String): Video resolution (e.g., "1920x1080")
- `frameRate` (Integer): Frames per second (typically 30)
- `isActive` (Boolean): Whether camera is currently on
- `position` (Enum): FRONT, BACK, EXTERNAL
- `hasPermission` (Boolean): Whether browser granted camera access
- `lightingQuality` (Float): Estimated lighting quality (0.0-1.0)
- `trackingConfidence` (Float): Hand tracking reliability (0.0-1.0)

---

### 9. HandLandmarks
**Description:** Coordinate data for hand/pose landmarks extracted by MediaPipe

**Attributes:**
- `landmarkId` (UUID): Unique identifier
- `timestamp` (DateTime): Capture time
- `frameNumber` (Integer): Sequential frame number
- `leftHandPoints` (Array<Point3D>): 21 left hand landmarks (x, y, z, visibility)
- `rightHandPoints` (Array<Point3D>): 21 right hand landmarks
- `posePoints` (Array<Point3D>): 33 body pose landmarks
- `handSize` (Float): Normalized hand size for distance scaling
- `isStable` (Boolean): Whether hand is stationary
- `averageMovement` (Float): Movement magnitude over recent frames

**Where Point3D is:**
- `x` (Float): Horizontal position (normalized 0.0-1.0)
- `y` (Float): Vertical position (normalized 0.0-1.0)
- `z` (Float): Depth from camera (normalized)
- `visibility` (Float): Confidence that point is visible (0.0-1.0)

---

### 10. GestureModel (LSTM)
**Description:** Machine learning model that classifies gestures

**Attributes:**
- `modelId` (UUID): Unique identifier
- `modelVersion` (String): Version number (e.g., "1.2.0")
- `architecture` (String): Model structure description
- `inputShape` (String): Expected input dimensions (e.g., "30x300")
- `outputClasses` (Integer): Number of gesture types (default: 8)
- `accuracy` (Float): Validation accuracy
- `fileSize` (Integer): Model file size in bytes
- `filePath` (String): Path to .h5 model file
- `trainedAt` (DateTime): Training completion time
- `trainingDuration` (Integer): Training time in seconds
- `sampleCount` (Integer): Total training samples used
- `isActive` (Boolean): Whether currently in use

---

### 11. UserSettings
**Description:** User preferences and configuration

**Attributes:**
- `settingsId` (UUID): Unique identifier
- `theme` (Enum): LIGHT, DARK, AUTO
- `language` (String): Interface language code (e.g., "en-US")
- `cameraPosition` (Enum): TOP_LEFT, TOP_RIGHT, BOTTOM_LEFT, BOTTOM_RIGHT
- `cameraSize` (Enum): SMALL, MEDIUM, LARGE
- `showCameraToAudience` (Boolean): Whether audience sees camera
- `showPositioningGuide` (Boolean): Display positioning overlay
- `showGestureFeedback` (Boolean): Display confidence scores
- `enabledGestures` (Array<String>): List of active gesture types
- `gestureSensitivity` (Enum): LOW, MEDIUM, HIGH
- `gestureCooldown` (Integer): Milliseconds between gesture triggers
- `dataContributionOptIn` (Boolean): Share data for model improvement
- `notificationsEnabled` (Boolean): Receive system notifications
- `defaultZoomIncrement` (Float): Zoom multiplier per gesture

---

### 12. AudienceMember (Viewer)
**Description:** Person viewing a presentation session

**Attributes:**
- `viewerId` (UUID): Unique identifier (anonymous allowed)
- `displayName` (String): Name shown in viewer list (optional)
- `joinedAt` (DateTime): When they joined session
- `leftAt` (DateTime): When they left (null if still viewing)
- `ipAddress` (String): IP for security/analytics
- `userAgent` (String): Browser/device info
- `isPresenter` (Boolean): False for audience members
- `viewQuality` (Enum): HD, SD, LOW (adaptive streaming)
- `interactionCount` (Integer): Number of interactions (chat, polls, etc.)

---

### 13. CalibrationData
**Description:** Results from user's gesture calibration session

**Attributes:**
- `calibrationId` (UUID): Unique identifier
- `completedAt` (DateTime): Calibration completion time
- `gestureScores` (Map<String, Float>): Confidence per gesture type
- `overallScore` (Float): Average calibration performance
- `recommendedGestures` (Array<String>): Gestures that work well
- `problematicGestures` (Array<String>): Gestures with low scores
- `lightingQuality` (Float): Assessed lighting during calibration
- `positionQuality` (Float): Assessed positioning
- `deviceInfo` (String): Camera and browser details
- `suggestions` (Array<String>): Improvement recommendations

---

### 14. PresentationHistory
**Description:** Record of a completed presentation session

**Attributes:**
- `historyId` (UUID): Unique identifier
- `completedAt` (DateTime): When session ended
- `durationMinutes` (Integer): Total presentation length
- `slidesNavigated` (Integer): Number of slide changes
- `gesturesUsed` (Map<String, Integer>): Count per gesture type
- `averageSlideTime` (Float): Seconds per slide
- `totalViewers` (Integer): Unique audience count
- `peakViewers` (Integer): Maximum concurrent viewers
- `gestureAccuracy` (Float): Average confidence
- `positionDriftIncidents` (Integer): Times user went out of frame
- `recordingUrl` (String): Video recording URL (if recorded)

---

### 15. TrainingData
**Description:** Anonymized gesture data contributed by users

**Attributes:**
- `dataId` (UUID): Unique identifier
- `gestureType` (String): Type of gesture performed
- `landmarkSequence` (Array<HandLandmarks>): 30-frame sequence
- `wasCorrectlyClassified` (Boolean): Whether model predicted correctly
- `userConfidence` (Float): How well gesture was performed
- `contributedAt` (DateTime): Upload timestamp
- `modelVersion` (String): Model version used for detection
- `isAnonymized` (Boolean): Always true (no user identification)
- `lightingCondition` (Enum): GOOD, FAIR, POOR
- `deviceType` (String): Generalized device info

---

## Relationships

### User Relationships
1. **User creates Presentation** (1:N)
   - One user creates multiple presentations
   - Each presentation belongs to one user

2. **User starts PresentationSession** (1:N)
   - One user starts multiple sessions
   - Each session has one presenter (user)

3. **User has UserSettings** (1:1)
   - One user has one settings profile
   - Settings belong to exactly one user

4. **User creates CustomGesture** (1:N)
   - One user can define multiple custom gestures
   - Each custom gesture belongs to one user

5. **User has PresentationHistory** (1:N)
   - One user has many historical sessions
   - Each history record belongs to one user

6. **User has CalibrationData** (1:N)
   - One user can have multiple calibration records
   - Each calibration belongs to one user

7. **User contributes TrainingData** (1:N)
   - One user contributes multiple data samples
   - Training data is anonymized (no direct reference to user in production)

### Presentation Relationships
8. **Presentation has Slide** (1:N)
   - One presentation contains multiple slides
   - Each slide belongs to one presentation

9. **Presentation is used in PresentationSession** (1:N)
   - One presentation can be presented multiple times
   - Each session uses exactly one presentation

### PresentationSession Relationships
10. **PresentationSession uses CameraFeed** (1:1)
    - One session uses one camera feed
    - Camera feed is active during one session at a time

11. **PresentationSession detects Gesture** (1:N)
    - One session detects many gestures
    - Each gesture detection belongs to one session

12. **PresentationSession has AudienceMember** (1:N)
    - One session has multiple viewers
    - Each viewer joins one session at a time

13. **PresentationSession creates PresentationHistory** (1:1)
    - Each session creates one history record when completed
    - Each history record represents one session

14. **PresentationSession navigates Slide** (N:M)
    - Session can display many slides
    - Same slide can be shown multiple times in a session

### Gesture Relationships
15. **Gesture is classified by GestureModel** (N:1)
    - Many gestures are classified by one model
    - One model classifies all gestures

16. **Gesture is defined by GestureDefinition** (N:1)
    - Many gesture instances follow one definition
    - One definition describes one gesture type

17. **Gesture or CustomGesture (inheritance/generalization)**
    - CustomGesture extends GestureDefinition
    - Shares common attributes, adds training-specific attributes

18. **Gesture is performed from HandLandmarks** (1:1)
    - Each gesture detection processes one sequence of landmarks
    - Each landmark sequence may or may not result in gesture detection

### Camera and Model Relationships
19. **CameraFeed captures HandLandmarks** (1:N)
    - One camera feed produces many landmark frames
    - Each landmark set comes from one camera

20. **HandLandmarks are processed by GestureModel** (N:1)
    - Many landmark sequences processed by one model
    - One model processes all landmark data

21. **GestureModel is trained with TrainingData** (1:N)
    - One model uses many training samples
    - Training data contributes to one model version

### Settings Relationships
22. **UserSettings enables GestureDefinition** (N:M)
    - Settings can enable multiple gestures
    - Same gesture can be enabled in multiple user settings

---

## Entity-Relationship Diagram

```
┌─────────────────────┐
│       User          │
│ ─────────────────── │
│ + userId (PK)       │
│ + email             │
│ + displayName       │
│ + accountType       │
│ + emailVerified     │
│ + createdAt         │
└──────────┬──────────┘
           │ creates (1:N)
           │
           ▼
┌─────────────────────┐          contains (1:N)      ┌─────────────────────┐
│   Presentation      │──────────────────────────────▶│      Slide          │
│ ─────────────────── │                               │ ─────────────────── │
│ + presentationId(PK)│                               │ + slideId (PK)      │
│ + userId (FK)       │                               │ + presentationId(FK)│
│ + title             │                               │ + slideNumber       │
│ + fileType          │                               │ + imageUrl          │
│ + slideCount        │                               │ + speakerNotes      │
└──────────┬──────────┘                               └─────────────────────┘
           │ used in (1:N)
           │
           ▼
┌─────────────────────┐          has (1:N)          ┌─────────────────────┐
│ PresentationSession │───────────────────────────▶│   AudienceMember    │
│ ─────────────────── │                             │ ─────────────────── │
│ + sessionId (PK)    │                             │ + viewerId (PK)     │
│ + presentationId(FK)│                             │ + sessionId (FK)    │
│ + userId (FK)       │                             │ + displayName       │
│ + shareableLink     │                             │ + joinedAt          │
│ + startTime         │                             │ + leftAt            │
│ + currentSlideIndex │                             └─────────────────────┘
│ + gestureRecognition│
│   Enabled           │
└──────────┬──────────┘
           │ uses (1:1)
           │
           ▼
┌─────────────────────┐          captures (1:N)     ┌─────────────────────┐
│    CameraFeed       │───────────────────────────▶│   HandLandmarks     │
│ ─────────────────── │                             │ ─────────────────── │
│ + feedId (PK)       │                             │ + landmarkId (PK)   │
│ + sessionId (FK)    │                             │ + feedId (FK)       │
│ + deviceId          │                             │ + timestamp         │
│ + resolution        │                             │ + leftHandPoints    │
│ + frameRate         │                             │ + rightHandPoints   │
│ + isActive          │                             │ + posePoints        │
│ + trackingConfidence│                             │ + handSize          │
└─────────────────────┘                             └──────────┬──────────┘
                                                               │ processed by
                                                               │
                                                               ▼
┌─────────────────────┐                             ┌─────────────────────┐
│ PresentationSession │          detects (1:N)      │      Gesture        │
│ ─────────────────── │───────────────────────────▶│ ─────────────────── │
│ (continued)         │                             │ + gestureId (PK)    │
└─────────────────────┘                             │ + sessionId (FK)    │
                                                    │ + gestureType       │
                                                    │ + confidence        │
                                                    │ + detectedAt        │
                                                    │ + handUsed          │
                                                    └──────────┬──────────┘
                                                               │ classified by
                                                               │
                                                               ▼
┌─────────────────────┐                             ┌─────────────────────┐
│   GestureModel      │                             │ GestureDefinition   │
│   (LSTM)            │                             │ ─────────────────── │
│ ─────────────────── │          defines (1:N)      │ + definitionId (PK) │
│ + modelId (PK)      │◀────────────────────────────│ + name              │
│ + modelVersion      │                             │ + type              │
│ + accuracy          │                             │ + description       │
│ + filePath          │                             │ + requiredHands     │
│ + trainedAt         │                             │ + isSystem          │
└──────────┬──────────┘                             └─────────────────────┘
           │ trained with                                      △
           │ (1:N)                                             │
           ▼                                                   │ extends
┌─────────────────────┐                             ┌─────────────────────┐
│   TrainingData      │                             │  CustomGesture      │
│ ─────────────────── │                             │ ─────────────────── │
│ + dataId (PK)       │                             │ + customGestureId   │
│ + modelVersion (FK) │                             │   (PK)              │
│ + gestureType       │                             │ + userId (FK)       │
│ + landmarkSequence  │                             │ + definitionId (FK) │
│ + contributedAt     │                             │ + name              │
│ + isAnonymized      │                             │ + modelPath         │
└─────────────────────┘                             │ + sampleCount       │
                                                    │ + createdAt         │
                                                    └─────────────────────┘

┌─────────────────────┐          has (1:1)          ┌─────────────────────┐
│       User          │───────────────────────────▶│   UserSettings      │
│ ─────────────────── │                             │ ─────────────────── │
│ (continued)         │                             │ + settingsId (PK)   │
└──────────┬──────────┘                             │ + userId (FK)       │
           │                                         │ + theme             │
           │ has (1:N)                               │ + cameraPosition    │
           │                                         │ + enabledGestures   │
           ▼                                         │ + gestureSensitivity│
┌─────────────────────┐                             └─────────────────────┘
│ CalibrationData     │
│ ─────────────────── │
│ + calibrationId (PK)│
│ + userId (FK)       │
│ + completedAt       │
│ + gestureScores     │
│ + overallScore      │
└─────────────────────┘

┌─────────────────────┐          creates (1:1)      ┌─────────────────────┐
│ PresentationSession │───────────────────────────▶│PresentationHistory  │
│ ─────────────────── │                             │ ─────────────────── │
│ (continued)         │                             │ + historyId (PK)    │
└─────────────────────┘                             │ + sessionId (FK)    │
                                                    │ + userId (FK)       │
                                                    │ + completedAt       │
                                                    │ + durationMinutes   │
                                                    │ + gesturesUsed      │
                                                    │ + totalViewers      │
                                                    └─────────────────────┘
```

**Legend:**
- `(PK)` = Primary Key
- `(FK)` = Foreign Key
- `1:1` = One-to-One relationship
- `1:N` = One-to-Many relationship
- `N:M` = Many-to-Many relationship
- `─▶` = Relationship direction

---

## Detailed Entity Descriptions

### User Entity

**Business Purpose:** Represents a registered presenter who uses Swipe to deliver presentations.

**Key Behaviors:**
- Create and upload presentations
- Start presentation sessions
- Customize gesture settings
- View presentation history and analytics
- Create custom gestures
- Opt-in to contribute training data

**Lifecycle:**
1. Created when user registers
2. Email verification required
3. Remains active throughout user's engagement
4. Can be deactivated (soft delete) if user closes account
5. Historical data preserved for analytics

**Constraints:**
- Email must be unique across all users
- Password must meet security requirements (min 8 chars, mixed case, numbers)
- Display name cannot contain profanity (content filter)

---

### PresentationSession Entity

**Business Purpose:** Represents a live presentation being delivered with gesture controls.

**Key Behaviors:**
- Load presentation slides
- Process real-time gestures
- Update current slide based on gestures
- Stream presentation to audience members
- Record session metrics
- Generate shareable link for audience

**Lifecycle:**
1. Created when user clicks "Start Presenting"
2. Active while presenter is presenting
3. Completed when user ends session or closes browser
4. Generates PresentationHistory record upon completion
5. Archived after 24 hours

**State Transitions:**
```
[Created] → [Calibrating] → [Active] → [Paused] → [Active] → [Ended]
                                   ↓
                            [Ended (Emergency)]
```

**Constraints:**
- One user can only have one active session at a time
- Session expires after 2 hours of inactivity
- Maximum 1000 concurrent viewers per session (free tier)
- Shareable link must be unique and unguessable

---

### Gesture Entity

**Business Purpose:** Represents a single detected gesture instance during a presentation.

**Key Behaviors:**
- Classify hand motion based on LSTM model output
- Trigger corresponding action (navigate slide, zoom, etc.)
- Log detection for analytics
- Apply cooldown to prevent duplicate triggers

**Lifecycle:**
1. HandLandmarks captured over 30 frames
2. LSTM model processes sequence
3. Gesture classified with confidence score
4. Action triggered if confidence > threshold (70%)
5. Logged to session history
6. Cooldown period starts (1 second default)

**Constraints:**
- Confidence must be ≥ 0.7 to trigger action
- Cooldown prevents same gesture type within 1 second
- Only enabled gestures are detected (per UserSettings)

---

### GestureModel (LSTM) Entity

**Business Purpose:** Machine learning model that classifies hand motion sequences into gesture types.

**Technical Details:**
- **Architecture:** 2-layer LSTM + Dense layers
- **Input:** 30 frames × 300 features (hand + pose landmarks)
- **Output:** 8 gesture probabilities (softmax)
- **Training:** Offline batch training on collected samples
- **Deployment:** Loaded once per session, runs inference in real-time

**Key Behaviors:**
- Process 30-frame sequences
- Output probability distribution over gesture classes
- Updated periodically with new training data
- Versioned for reproducibility

**Lifecycle:**
1. Trained offline with collected gesture samples
2. Validated on test set (target >85% accuracy)
3. Deployed to production
4. Loaded into memory when session starts
5. Runs inference every frame (30 fps)
6. Replaced when new version available

**Constraints:**
- Model file size must be <10 MB (for fast loading)
- Inference latency must be <30ms per prediction
- Minimum validation accuracy of 85% required for deployment

---

### HandLandmarks Entity

**Business Purpose:** Raw coordinate data extracted from webcam frames by MediaPipe.

**Technical Details:**
- **Left/Right Hand:** 21 landmarks each (finger joints, palm, wrist)
- **Pose:** 33 landmarks (shoulders, arms, torso for context)
- **Coordinates:** Normalized (0.0-1.0) for resolution independence
- **Z-depth:** Relative depth from camera

**Key Behaviors:**
- Captured at 30 fps
- Normalized by hand size (wrist to middle finger tip distance)
- Buffered in sequences of 30 for gesture detection
- Used for stability detection (movement threshold)

**Constraints:**
- All coordinates normalized to [0.0, 1.0] range
- Visibility score must be >0.5 for reliable tracking
- Sequences must be complete (30 frames) for gesture classification

---

### CalibrationData Entity

**Business Purpose:** Record of user's initial gesture calibration to assess system compatibility.

**Key Behaviors:**
- Guide user through performing each gesture type
- Measure detection confidence for each gesture
- Identify problematic gestures (low confidence)
- Provide recommendations for improvement
- Store baseline for future comparison

**Lifecycle:**
1. Created during first-time user onboarding
2. Updated if user re-runs calibration
3. Used to recommend optimal gesture set
4. Referenced for troubleshooting

**Constraints:**
- Requires at least 5 successful detections per gesture
- Overall score must be >60% to pass calibration
- Can be retaken unlimited times

---

## Business Rules

### Presentation Rules
1. **File Upload Limits:**
   - Maximum file size: 50 MB
   - Supported formats: PDF, PPTX, KEY, ODP, Google Slides URL
   - Maximum slides: 500 per presentation

2. **Session Management:**
   - One active session per user at a time
   - Sessions automatically end after 2 hours
   - Maximum 24-hour session recording

3. **Sharing Rules:**
   - Public presentations can be viewed by anyone with link
   - Private presentations require authentication
   - Links expire 24 hours after session ends

### Gesture Detection Rules
4. **Recognition Thresholds:**
   - Minimum confidence: 70% to trigger action
   - Cooldown period: 1 second between same gesture type
   - Maximum gesture rate: 5 per second (spam prevention)

5. **Enabled Gestures:**
   - At least one navigation gesture must be enabled
   - Users can disable individual gestures
   - Custom gestures limited to 10 per user

6. **Calibration Requirements:**
   - First-time users must complete calibration
   - Calibration can be skipped (uses defaults)
   - Re-calibration recommended every 30 days

### Camera and Positioning Rules
7. **Camera Requirements:**
   - Minimum resolution: 640×480
   - Recommended: 1280×720 or higher
   - Frame rate: 30 fps minimum

8. **Positioning Guidelines:**
   - Optimal distance: 3-5 feet from camera
   - Hands must be visible above waist level
   - Adequate lighting required (brightness >40%)

### User Account Rules
9. **Account Types:**
   - Free: 10 presentations/month, 50 viewers max
   - Premium: Unlimited presentations, 1000 viewers max
   - Enterprise: Unlimited + custom features

10. **Data Privacy:**
    - Training data contribution is opt-in only
    - All contributed data is anonymized
    - Users can request data deletion anytime

### Model Training Rules
11. **Training Data Requirements:**
    - Minimum 30 samples per gesture class
    - Balanced dataset (equal samples per class)
    - Validation accuracy >85% required for deployment

12. **Model Updates:**
    - Models versioned (semantic versioning)
    - Backward compatible with older data
    - Users notified of accuracy improvements

---

## Data Constraints

### Primary Key Constraints
- All entities have a UUID primary key
- UUIDs generated using UUID v4 (random)
- UUIDs must be unique across entire system

### Foreign Key Constraints
- All foreign keys reference valid primary keys
- Cascading deletes configured for dependent entities:
  - Delete User → Delete UserSettings, CalibrationData
  - Delete Presentation → Delete Slides
  - Delete Session → Delete Gestures, AudienceMembers
- Soft deletes used for historical data (set `deletedAt` timestamp)

### Unique Constraints
- User.email must be unique
- PresentationSession.shareableLink must be unique
- CustomGesture.name must be unique per user

### Not Null Constraints
- User: userId, email, passwordHash, createdAt
- Presentation: presentationId, userId, title, fileType
- PresentationSession: sessionId, userId, presentationId, startTime
- Gesture: gestureId, sessionId, gestureType, confidence, detectedAt

### Check Constraints
- Gesture.confidence: 0.0 ≤ confidence ≤ 1.0
- User.accountType: must be in {FREE, PREMIUM, ENTERPRISE}
- Slide.slideNumber: slideNumber > 0
- PresentationSession.currentSlideIndex: 0 ≤ index < presentation.slideCount
- PresentationSession.zoomLevel: 1.0 ≤ zoomLevel ≤ 4.0

### String Length Constraints
- User.email: max 255 characters
- User.displayName: max 100 characters
- Presentation.title: max 200 characters
- GestureDefinition.name: max 50 characters
- CustomGesture.description: max 500 characters

### Enumeration Constraints
- AccountType: FREE, PREMIUM, ENTERPRISE
- GestureType: SWIPE_LEFT, SWIPE_RIGHT, ZOOM_IN, ZOOM_OUT, POINT, PAN, CUSTOM, NONE
- HandUsed: LEFT, RIGHT, BOTH
- FileType: PDF, PPTX, GSLIDES, KEYNOTE, ODP
- CameraPosition: TOP_LEFT, TOP_RIGHT, BOTTOM_LEFT, BOTTOM_RIGHT
- Sensitivity: LOW, MEDIUM, HIGH
- Theme: LIGHT, DARK, AUTO

---

## Traceability to Use Cases

### Use Case to Entity Mapping

| Use Case | Primary Entities Involved |
|----------|---------------------------|
| UC-001: Navigate Slides | PresentationSession, Gesture, Slide, HandLandmarks, GestureModel |
| UC-002: Zoom Into Content | PresentationSession, Gesture, Slide |
| UC-006: Start Presentation Session | User, Presentation, PresentationSession, CameraFeed |
| UC-010: Position Camera for Optimal Tracking | CameraFeed, HandLandmarks, UserSettings |
| UC-011: Calibrate Camera Position | CalibrationData, User, GestureDefinition, Gesture |
| UC-014: Customize Enabled Gestures | UserSettings, GestureDefinition |
| UC-015: Create Custom Gestures | CustomGesture, User, TrainingData, GestureModel |
| UC-017: Contribute Data to System Improvement | TrainingData, User, UserSettings |
| UC-018: Create User Account | User, UserSettings |
| UC-020: Configure Presentation Settings | UserSettings, User |

---

## Evolution and Versioning

### Domain Model Versioning
- **Version 1.0:** Initial domain model with core entities
- **Future versions** will be tracked with change log

### Anticipated Changes
1. **Multi-Presenter Support:**
   - New entity: `PresenterRole` (co-presenters in same session)
   - Relationship: PresentationSession has multiple Users

2. **Audience Interaction:**
   - New entity: `AudienceReaction` (emoji reactions, polls)
   - Relationship: AudienceMember creates AudienceReaction

3. **Integration Entities:**
   - New entity: `ExternalPlatform` (Zoom, Teams, Meet)
   - Relationship: PresentationSession integrates with ExternalPlatform

4. **Advanced Analytics:**
   - New entity: `GestureAnalytics` (ML insights on gesture usage)
   - Relationship: User has GestureAnalytics reports

---

## Revision History

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.0 | 2025-11-18 | Initial domain model | Team 22 |

---

## References
- Use Cases Document (use_cases.md)
- User Stories Document (user_stories.md)
- MediaPipe Hands Documentation
- LSTM Gesture Recognition Research Papers
- Entity-Relationship Modeling Best Practices
