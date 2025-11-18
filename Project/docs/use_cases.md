# Swipe - Use Cases

## Document Information
**Project Name:** Swipe
**Version:** 1.0
**Last Updated:** 2025-11-18
**Purpose:** Define comprehensive use cases for the Swipe gesture-controlled presentation system

---

## Table of Contents
1. [Overview](#overview)
2. [Actors](#actors)
3. [Use Cases by Category](#use-cases-by-category)
4. [Detailed Use Cases](#detailed-use-cases)
5. [Future Use Cases](#future-use-cases)

---

## Overview

Swipe is a touchless gesture recognition system that allows presenters to control their presentations using hand gestures detected through a webcam. The system uses computer vision (MediaPipe) and machine learning (LSTM neural networks) to recognize gestures in real-time and translate them into presentation controls.

**Core Value Proposition:**
- Enable hands-free presentation control for a more engaging experience
- Reduce dependency on clickers, keyboards, or mice during presentations
- Provide natural, intuitive controls through hand movements
- Support both in-person and remote presentations

---

## Actors

### Primary Actors

1. **Presenter (Primary User)**
   - Individual delivering a presentation
   - Wants to control slides using hand gestures
   - May be presenting in-person or remotely (virtual meetings)
   - Varying levels of technical expertise

2. **Audience Member**
   - Views the presentation
   - Sees the presenter's camera feed (optional)
   - Experiences the gesture-controlled presentation
   - May provide feedback on the presentation experience

### Secondary Actors

3. **System Administrator**
   - Manages the Swipe platform
   - Handles user authentication and data
   - Monitors system performance
   - Manages training data collection (if opted-in)

4. **Model Trainer**
   - Works with collected gesture data to improve the ML model
   - Analyzes gesture recognition accuracy
   - Updates and deploys improved models

---

## Use Cases by Category

### A. Core Presentation Control
- UC-001: Navigate Slides
- UC-002: Zoom Into Content
- UC-003: Zoom Out of Content
- UC-004: Point at Content
- UC-005: Pan Across Slides

### B. Session Management
- UC-006: Start Presentation Session
- UC-007: Upload Presentation File
- UC-008: End Presentation Session
- UC-009: Pause/Resume Gesture Recognition

### C. Camera & Positioning
- UC-010: Position Camera for Optimal Tracking
- UC-011: Calibrate Camera Position
- UC-012: Receive Position Feedback
- UC-013: Adjust Camera Visibility Settings

### D. Personalization & Training
- UC-014: Customize Enabled Gestures
- UC-015: Create Custom Gestures
- UC-016: Train Personal Gesture Model
- UC-017: Contribute Data to System Improvement

### E. User Account & Settings
- UC-018: Create User Account
- UC-019: Log In to Account
- UC-020: Configure Presentation Settings
- UC-021: Save Preferences Across Sessions
- UC-022: View Gesture Help/Tutorial

### F. Advanced Features
- UC-023: Enable Easter Eggs
- UC-024: Share Presentation Link
- UC-025: Record Presentation
- UC-026: Access Presentation History

---

## Detailed Use Cases

### UC-001: Navigate Slides

**Primary Actor:** Presenter
**Goal:** Move forward or backward through presentation slides using gestures
**Preconditions:**
- User is logged in and has started a presentation session
- Webcam is active and positioned correctly
- Gesture recognition is enabled

**Main Success Scenario:**
1. Presenter performs a "swipe right" gesture (hand moves left to right)
2. System detects the gesture through webcam
3. MediaPipe extracts hand landmarks over 30 frames
4. LSTM model classifies the motion as "SWIPE_RIGHT" with confidence >70%
5. System advances to the next slide
6. Visual feedback confirms the slide change
7. Presentation continues with new slide displayed

**Alternative Flows:**
- 2a. System fails to detect gesture (hand out of frame)
  - 2a1. System displays positioning guide to help user reposition
  - 2a2. User adjusts position
  - 2a3. Resume from step 2

- 4a. Confidence is between 50-70%
  - 4a1. System waits for clearer gesture
  - 4a2. User repeats gesture more distinctly
  - 4a3. Resume from step 2

- 4b. User performs "swipe left" gesture
  - 4b1. System classifies as "SWIPE_LEFT"
  - 4b2. System goes to previous slide
  - 4b3. Visual feedback confirms

**Postconditions:**
- Slide index is updated
- New slide content is displayed
- Gesture is logged (cooldown timer starts to prevent duplicate detection)

**Special Requirements:**
- Gesture detection latency must be <200ms
- System must handle rapid successive gestures (cooldown mechanism)
- Works with both left and right hands

---

### UC-002: Zoom Into Content

**Primary Actor:** Presenter
**Goal:** Zoom into a specific area of the slide to emphasize content
**Preconditions:**
- Presentation session is active
- Camera can detect both hands
- Zoom gesture is enabled in settings

**Main Success Scenario:**
1. Presenter brings both hands close together (pinch position)
2. Presenter pulls hands apart while keeping them visible
3. System tracks both hands over 30 frames
4. LSTM model detects "ZOOM_IN" pattern
5. System smoothly zooms into the center of the slide
6. Zoomed view is displayed to both presenter and audience

**Alternative Flows:**
- 2a. Hands move apart too quickly
  - 2a1. System fails to capture complete gesture
  - 2a2. User repeats gesture at moderate speed
  - 2a3. Resume from step 2

- 5a. Already at maximum zoom level
  - 5a1. System provides haptic/visual feedback that zoom limit is reached
  - 5a2. No zoom action taken

**Postconditions:**
- Slide is zoomed in by predetermined factor (e.g., 1.5x)
- Zoom level is tracked for subsequent zoom out
- Center of zoom is recorded

**Special Requirements:**
- Zoom must be smooth (animated over 300-500ms)
- Must support incremental zooming (multiple zoom gestures)
- Both presenter and audience see synchronized zoom

---

### UC-003: Zoom Out of Content

**Primary Actor:** Presenter
**Goal:** Return to normal view after zooming in
**Preconditions:**
- Slide is currently in zoomed state
- Both hands are visible to camera

**Main Success Scenario:**
1. Presenter starts with hands apart
2. Presenter brings hands together (reverse of zoom in)
3. System tracks hand movement over 30 frames
4. LSTM detects "ZOOM_OUT" gesture
5. System smoothly zooms out to previous zoom level or normal view
6. Normal view restored

**Alternative Flows:**
- 5a. Already at normal zoom level
  - 5a1. System provides feedback that already at normal view
  - 5a2. No action taken

**Postconditions:**
- Slide returns to normal or less zoomed view
- Zoom level counter is decremented

---

### UC-006: Start Presentation Session

**Primary Actor:** Presenter
**Goal:** Begin a gesture-controlled presentation session
**Preconditions:**
- User has a valid account (or guest mode is enabled)
- Presentation file (PDF, PPTX, or Google Slides link) is ready
- Webcam is available

**Main Success Scenario:**
1. User logs into Swipe platform
2. User clicks "Start New Presentation" button
3. System displays upload/selection interface
4. User uploads presentation file or provides link
5. System processes and loads presentation slides
6. System requests webcam permission
7. User grants webcam access
8. System initializes MediaPipe hand tracking
9. System loads trained LSTM gesture recognition model
10. Camera preview is displayed with positioning guide
11. User positions themselves within the guide circle
12. Guide turns green indicating optimal position
13. System displays "Ready to Present" confirmation
14. User confirms and presentation session starts
15. First slide is displayed
16. Gesture recognition is active
17. Presenter can share screen/link with audience

**Alternative Flows:**
- 6a. Webcam permission denied
  - 6a1. System displays error message
  - 6a2. System provides instructions to enable camera
  - 6a3. User enables camera and resumes from step 6

- 8a. MediaPipe fails to initialize
  - 8a1. System displays technical error
  - 8a2. System offers fallback keyboard controls
  - 8a3. User can continue with keyboard or troubleshoot

- 10a. User is out of optimal position
  - 10a1. Guide shows directional arrows
  - 10a2. User adjusts position
  - 10a3. System continuously updates position feedback
  - 10a4. Resume from step 11 when positioned correctly

**Postconditions:**
- Presentation session is created with unique ID
- Webcam feed is active
- Gesture recognition is running
- Presentation is accessible via shareable link
- Session is saved to user's presentation history

**Special Requirements:**
- Support PDF, PPTX, Google Slides, Keynote files
- WebRTC for real-time camera streaming
- Session must be shareable for audience viewing
- Settings must persist from previous sessions

---

### UC-010: Position Camera for Optimal Tracking

**Primary Actor:** Presenter
**Goal:** Achieve optimal camera positioning for reliable gesture detection
**Preconditions:**
- Camera is active
- Positioning calibration mode is initiated

**Main Success Scenario:**
1. User starts presentation or clicks "Check Camera Position"
2. System activates camera preview with overlay guides
3. System displays optimal positioning zone (circle overlay)
4. System shows presenter's current position
5. Presenter sees distance indicators (too close/too far)
6. Presenter adjusts distance to 3-5 feet from camera
7. Positioning circle turns yellow (acceptable range)
8. Presenter centers themselves in the frame
9. System detects hands are fully visible
10. Positioning circle turns green (optimal position)
11. System confirms "Perfect! Ready to present"
12. User can proceed with presentation

**Alternative Flows:**
- 5a. Presenter too close to camera
  - 5a1. Circle is red, message "Move back" displayed
  - 5a2. Presenter steps back
  - 5a3. Resume from step 6

- 5b. Presenter too far from camera
  - 5b1. Circle is red, message "Move closer" displayed
  - 5b2. Presenter moves forward
  - 5b3. Resume from step 6

- 8a. Presenter is off-center (too far left/right)
  - 8a1. Directional arrow shows which way to move
  - 8a2. Presenter adjusts lateral position
  - 8a3. Resume from step 8

- 9a. Hands are not visible or partially obscured
  - 9a1. Warning message: "Ensure both hands are visible"
  - 9a2. Presenter adjusts hand position
  - 9a3. Resume from step 9

- 10a. Lighting is poor
  - 10a1. System detects low confidence in hand landmarks
  - 10a2. Warning: "Improve lighting - face a window or light source"
  - 10a3. Presenter adjusts lighting
  - 10a4. Resume from step 5

**Postconditions:**
- Presenter is in optimal position for gesture detection
- System achieves >85% hand tracking confidence
- Positioning settings are saved for next session
- Continuous position monitoring remains active during presentation

**Special Requirements:**
- Real-time feedback with <100ms latency
- Visual guides must be intuitive and non-intrusive
- Position monitoring runs in background during presentation
- Gentle reminders if presenter drifts out of optimal zone

---

### UC-011: Calibrate Camera Position

**Primary Actor:** Presenter
**Goal:** Perform initial calibration to establish baseline for gesture detection
**Preconditions:**
- User is in position
- Camera is active

**Main Success Scenario:**
1. System prompts "Let's calibrate your setup"
2. Instructions displayed: "Perform a thumbs up gesture"
3. User gives thumbs up gesture
4. System detects thumbs up with confidence >70%
5. System confirms: "Great! Now try a swipe right"
6. User performs swipe right gesture
7. System detects swipe successfully
8. System asks user to perform remaining gestures (swipe left, zoom in, zoom out)
9. User completes all calibration gestures
10. System analyzes gesture performance
11. System provides confidence scores for each gesture
12. System confirms: "Calibration complete! All gestures working well"
13. Calibration data is saved to user profile

**Alternative Flows:**
- 4a. Thumbs up not detected clearly
  - 4a1. System: "Try again - make sure hand is fully visible"
  - 4a2. User adjusts and repeats
  - 4a3. Resume from step 3

- 10a. Some gestures have low confidence (<60%)
  - 10a1. System identifies problematic gestures
  - 10a2. System offers tips for improving those gestures
  - 10a3. User practices those gestures again
  - 10a4. Resume from step 9

- 11a. Overall performance is poor (<70% average)
  - 11a1. System suggests adjusting lighting/position
  - 11a2. System offers to disable poorly performing gestures
  - 11a3. User makes adjustments
  - 11a4. Restart calibration from step 1

**Postconditions:**
- Calibration baseline is established
- User confidence in system is increased
- Problematic gestures are identified
- Recommendations for improvement are provided

**Special Requirements:**
- Calibration should take <2 minutes
- Clear visual examples of each gesture
- Progress indicator showing calibration status
- Option to skip calibration (use defaults)

---

### UC-014: Customize Enabled Gestures

**Primary Actor:** Presenter
**Goal:** Enable or disable specific gestures based on presentation needs
**Preconditions:**
- User is logged in
- User has access to settings page

**Main Success Scenario:**
1. User navigates to Settings > Gestures
2. System displays list of all available gestures with toggle switches
3. Each gesture shows:
   - Name (e.g., "Swipe Right")
   - Description ("Navigate to next slide")
   - Current status (Enabled/Disabled)
   - Action mapping (what happens when detected)
4. User clicks toggle to disable "Zoom In" gesture
5. System updates settings and displays confirmation
6. User enables "Custom Gesture 1" and maps it to "Start/Stop timer"
7. System saves custom mapping
8. User clicks "Save Changes"
9. System applies settings to active session (if in presentation)
10. Confirmation message: "Gesture settings updated"

**Alternative Flows:**
- 4a. User disables all navigation gestures
  - 4a1. System warns: "You must have at least one navigation gesture enabled"
  - 4a2. User re-enables at least one navigation gesture
  - 4a3. Resume from step 8

- 6a. User wants to map custom gesture
  - 6a1. User clicks "Add Custom Gesture"
  - 6a2. System prompts user to perform gesture 5 times
  - 6a3. System learns gesture pattern
  - 6a4. User assigns action to gesture
  - 6a5. Resume from step 8

**Postconditions:**
- Gesture configuration is saved to user profile
- Only enabled gestures are recognized during presentations
- Custom mappings are applied
- Settings persist across sessions

**Special Requirements:**
- Changes should apply immediately to active sessions
- Must support gesture preview/testing before saving
- Provide recommended gesture sets for different use cases

---

### UC-015: Create Custom Gestures

**Primary Actor:** Presenter
**Goal:** Define and train a custom gesture for specific presentation needs
**Preconditions:**
- User has completed standard calibration
- Custom gesture feature is enabled
- Sufficient camera quality for tracking

**Main Success Scenario:**
1. User navigates to Settings > Custom Gestures
2. User clicks "Create New Custom Gesture"
3. System prompts for gesture name (e.g., "Peace Sign for Q&A")
4. User enters name and description
5. System displays training interface
6. System instructs: "Perform your gesture 30 times"
7. User performs gesture (e.g., peace sign)
8. System counts and captures 30 samples
9. Progress bar shows "15/30 samples captured"
10. User completes all 30 samples
11. System processes samples using LSTM training pipeline
12. System validates gesture is distinct from existing gestures
13. System asks user to select action for this gesture
14. User selects "Open Q&A mode"
15. User clicks "Train and Save"
16. System trains mini-model for this gesture (takes ~2 minutes)
17. System displays: "Custom gesture 'Peace Sign for Q&A' created!"
18. System adds gesture to enabled gestures list
19. User can test gesture immediately

**Alternative Flows:**
- 12a. Custom gesture too similar to existing gesture
  - 12a1. System warns: "This gesture looks like 'Swipe Right' - try a more distinct motion"
  - 12a2. User creates different gesture
  - 12a3. Resume from step 6

- 16a. Training fails due to insufficient variation
  - 16a1. System: "Need more variation in samples"
  - 16a2. System asks for 20 additional samples
  - 16a3. User provides more samples
  - 16a4. Resume from step 11

**Postconditions:**
- Custom gesture is added to user's gesture library
- Gesture is recognized in future presentations
- Training data is stored for model improvement
- Custom gesture can be shared with other users (optional)

**Special Requirements:**
- Training should complete within 5 minutes
- Support for 5-10 custom gestures per user
- Visual feedback during sample collection
- Option to delete/retrain custom gestures

---

### UC-017: Contribute Data to System Improvement

**Primary Actor:** Presenter
**Goal:** Opt-in to share gesture data to improve the ML model for all users
**Preconditions:**
- User account exists
- Presentation sessions have been completed

**Main Success Scenario:**
1. User navigates to Settings > Privacy & Data
2. System displays data contribution options:
   - "Help improve Swipe by sharing anonymized gesture data"
   - Explanation of what data is collected
   - Privacy policy link
   - Transparency about how data is used
3. User reads information
4. User toggles "Contribute Data" to ON
5. System displays consent agreement
6. User accepts consent
7. System confirms: "Thank you! Your data will help make Swipe better for everyone"
8. System begins collecting anonymized gesture samples during future presentations
9. Data includes:
   - Landmark sequences (no video/images)
   - Gesture type performed
   - Detection confidence
   - Performance metrics
10. System periodically uploads data to secure server
11. User receives notification: "Your contribution helped improve gesture accuracy by 2%!"

**Alternative Flows:**
- 4a. User wants to opt-out after previously opting in
  - 4a1. User toggles "Contribute Data" to OFF
  - 4a2. System stops collecting data
  - 4a3. System asks if user wants to delete previously collected data
  - 4a4. User chooses to keep or delete
  - 4a5. System confirms opt-out

- 10a. Data upload fails (network issue)
  - 10a1. System queues data locally
  - 10a2. Retry on next session
  - 10a3. User is not notified of temporary failure

**Postconditions:**
- User's data contribution preference is saved
- Anonymized data collection is active/inactive based on choice
- Data is securely stored and transmitted
- User can view their contribution impact

**Special Requirements:**
- Full transparency about data collection
- GDPR/privacy law compliance
- Data must be truly anonymized (no PII)
- User can request data deletion at any time
- Opt-in only (never default to on)

---

### UC-018: Create User Account

**Primary Actor:** Presenter
**Goal:** Create a Swipe account to save settings and presentation history
**Preconditions:**
- User has access to Swipe platform
- User has valid email address

**Main Success Scenario:**
1. User navigates to Swipe landing page
2. User clicks "Sign Up" button
3. System displays registration form:
   - Email address
   - Password (with strength indicator)
   - Confirm password
   - Display name
   - Agree to Terms of Service
4. User enters information
5. User clicks "Create Account"
6. System validates email format
7. System checks password strength (minimum 8 characters, mix of letters/numbers)
8. System verifies email is not already registered
9. System creates account
10. System sends verification email
11. System displays: "Account created! Check your email to verify"
12. User opens verification email
13. User clicks verification link
14. System verifies email and activates account
15. System redirects to dashboard
16. Welcome tutorial is displayed (optional)

**Alternative Flows:**
- 8a. Email already registered
  - 8a1. System displays: "Email already in use - try logging in or reset password"
  - 8a2. User can navigate to login or password reset
  - 8a3. End use case

- 7a. Password too weak
  - 7a1. System displays: "Password must be at least 8 characters with letters and numbers"
  - 7a2. User enters stronger password
  - 7a3. Resume from step 5

- 10a. Email delivery fails
  - 10a1. System displays: "Email sent! Didn't receive it? Click here to resend"
  - 10a2. User can request resend
  - 10a3. Resume from step 10

**Postconditions:**
- User account is created and verified
- Default settings are initialized
- User is logged in
- Dashboard is accessible
- User can start presentations

**Special Requirements:**
- OAuth support (Google, Microsoft SSO)
- Guest mode available without account
- Account creation takes <2 minutes
- Email verification required before full access

---

### UC-020: Configure Presentation Settings

**Primary Actor:** Presenter
**Goal:** Customize how presentations appear to self and audience
**Preconditions:**
- User is logged in
- User is on settings page

**Main Success Scenario:**
1. User navigates to Settings > Presentation Display
2. System displays configuration options:

   **Camera Visibility:**
   - [ ] Show my camera to audience
   - Camera position: Top-left / Top-right / Bottom-left / Bottom-right
   - Camera size: Small / Medium / Large

   **Presenter View:**
   - [ ] Show positioning guide during presentation
   - [ ] Show gesture feedback overlay
   - [ ] Display current gesture confidence
   - [ ] Show slide notes

   **Audience View:**
   - Camera visibility: Yes / No
   - Full screen slides: Yes / No
   - Show presenter cursor: Yes / No

3. User enables "Show my camera to audience"
4. User selects camera position: "Top-right"
5. User chooses camera size: "Small"
6. User enables "Show positioning guide during presentation"
7. User disables "Display current gesture confidence" (to avoid distraction)
8. User clicks "Preview" to see how settings look
9. System shows preview of presenter and audience views
10. User confirms settings are satisfactory
11. User clicks "Save Settings"
12. System saves preferences to user profile
13. Confirmation: "Presentation settings saved"

**Alternative Flows:**
- 8a. User wants to test with live camera
  - 8a1. User clicks "Test Live"
  - 8a2. System activates camera preview
  - 8a3. User sees real-time preview with settings applied
  - 8a4. Resume from step 10

**Postconditions:**
- Settings are saved to user profile
- Settings apply to all future presentations
- Preview accurately reflects actual presentation view
- Can be overridden per-presentation if needed

**Special Requirements:**
- Real-time preview for all settings
- Responsive design for different screen sizes
- Support for accessibility options
- Export/import settings for sharing with team

---

### UC-022: View Gesture Help/Tutorial

**Primary Actor:** Presenter (New User)
**Goal:** Learn how to perform gestures correctly for optimal recognition
**Preconditions:**
- User has access to Swipe platform
- Camera is available (for interactive tutorial)

**Main Success Scenario:**
1. User clicks "Help" or "Gesture Tutorial" from dashboard/settings
2. System displays tutorial welcome screen:
   - "Welcome to Swipe! Let's learn gesture controls"
   - Options: "Interactive Tutorial" or "View Guide"
3. User selects "Interactive Tutorial"
4. System activates camera
5. Tutorial shows first gesture: "Swipe Right"
   - Animation demonstrates proper motion
   - Instructions: "Move hand from left to right smoothly"
   - Tips: "Use your whole hand, not just fingers"
6. System prompts: "Now you try it!"
7. User performs swipe right gesture
8. System provides real-time feedback:
   - If correct: "Great job! ✓"
   - If incorrect: "Try moving more smoothly →"
9. User successfully performs gesture
10. Tutorial advances to next gesture: "Swipe Left"
11. Process repeats for each gesture (8 total)
12. For two-handed gestures (zoom in/out):
    - System shows both hand positions
    - Demonstrates synchronized movement
    - User practices
13. Tutorial complete: "You've mastered all gestures!"
14. System offers: "Take a practice test" or "Start Presenting"
15. User clicks "Start Presenting"
16. Tutorial ends, user is ready to use Swipe

**Alternative Flows:**
- 3a. User selects "View Guide" instead
  - 3a1. System displays static guide with images/videos
  - 3a2. User can reference guide anytime
  - 3a3. End tutorial

- 7a. User struggles with gesture (3+ failed attempts)
  - 7a1. System offers: "Need help? Watch video demonstration"
  - 7a2. User watches detailed video
  - 7a3. User tries again
  - 7a4. Resume from step 7

- 14a. User chooses "Take a practice test"
  - 14a1. System randomly calls out gestures
  - 14a2. User performs them
  - 14a3. System scores performance
  - 14a4. System provides feedback
  - 14a5. Resume from step 15

**Postconditions:**
- User understands all available gestures
- User has practiced each gesture
- User confidence in system is high
- Tutorial completion is tracked in profile

**Special Requirements:**
- Tutorial is skippable (for experienced users)
- Available in multiple languages
- Accessible mode for users with limited mobility
- Progress is saved (can resume later)

---

### UC-023: Enable Easter Eggs

**Primary Actor:** Presenter
**Goal:** Discover and activate fun hidden features in Swipe
**Preconditions:**
- User has completed at least 5 presentations
- Easter eggs feature is unlocked

**Main Success Scenario:**
1. User performs secret gesture sequence (e.g., double peace sign)
2. System detects easter egg gesture
3. Fun animation plays (e.g., confetti on screen)
4. System unlocks achievement: "Secret Master!"
5. New presentation theme unlocked
6. User receives notification of discovery
7. Easter egg is added to user's collection
8. User can enable/disable easter egg in settings

**Alternative Flows:**
- 1a. User discovers easter egg by accident
  - 1a1. System surprises user with animation
  - 1a2. System explains what happened
  - 1a3. Resume from step 4

**Examples of Easter Eggs:**
- Konami code gesture sequence unlocks retro theme
- Triple swipe activates slide shuffle mode
- Specific gesture on April 1st activates special mode
- Reaching 100 presentations unlocks custom avatars

**Postconditions:**
- Easter egg is permanently unlocked
- Feature can be toggled on/off
- Achievement is recorded
- User delight is increased

**Special Requirements:**
- Easter eggs should be delightful, not disruptive
- Should not interfere with core functionality
- Discoverable through hints/community sharing
- Optional to maintain professional environment

---

## Future Use Cases

These use cases are planned for future releases:

### UC-027: Integrate with Video Conferencing (Zoom/Teams/Meet)
Enable Swipe gestures to work directly within popular video conferencing platforms.

### UC-028: Multi-Presenter Mode
Support presentations with multiple presenters taking turns, each with their own gesture profiles.

### UC-029: Audience Interaction Gestures
Allow audience members to use gestures for Q&A, polling, or reactions.

### UC-030: Mobile Presenter Companion App
Provide a mobile app for presenters to monitor gesture status and control fallback.

### UC-031: Analytics Dashboard
Show presenters statistics on gesture usage, presentation engagement, and performance.

### UC-032: Team/Organization Accounts
Support enterprise accounts with shared gesture libraries and training.

### UC-033: Offline Mode
Enable gesture recognition without internet connection using local models.

### UC-034: Accessibility Gestures
Custom gesture sets for users with limited mobility or other accessibility needs.

### UC-035: Voice + Gesture Multimodal Control
Combine voice commands with gestures for enhanced control.

### UC-036: Smart Slide Recommendations
AI suggests optimal slides to navigate to based on gesture patterns and content.

---

## Use Case Relationships

### Dependencies
- UC-006 (Start Presentation) requires UC-018 (Create Account) or guest mode
- UC-015 (Create Custom Gestures) requires UC-011 (Calibrate Camera)
- UC-017 (Contribute Data) requires UC-018 (Create Account)

### Includes
- UC-001 (Navigate Slides) includes UC-010 (Position Camera) if positioning is off
- UC-006 (Start Presentation) includes UC-011 (Calibrate Camera) for first-time users

### Extends
- UC-023 (Easter Eggs) extends UC-001 (Navigate Slides) with fun features
- UC-015 (Custom Gestures) extends UC-014 (Customize Gestures)

---

## Domain Model Traceability

This section maps each use case to the primary domain entities involved. See **domain_model.md** for detailed entity definitions.

### Core Use Cases → Entities

| Use Case | Primary Entities | Key Relationships |
|----------|------------------|-------------------|
| UC-001: Navigate Slides | PresentationSession, Gesture, Slide, HandLandmarks, GestureModel | Session detects Gesture → navigates Slide |
| UC-002: Zoom Into Content | PresentationSession, Gesture, Slide | Gesture triggers zoom on Slide |
| UC-003: Zoom Out of Content | PresentationSession, Gesture, Slide | Gesture triggers zoom out on Slide |
| UC-004: Point at Content | PresentationSession, Gesture, Slide, HandLandmarks | HandLandmarks create cursor on Slide |
| UC-005: Pan Across Slides | PresentationSession, Gesture | Gesture moves viewport |
| UC-006: Start Presentation Session | User, Presentation, PresentationSession, CameraFeed, GestureModel | User creates Session using Presentation |
| UC-007: Upload Presentation File | User, Presentation, Slide | User uploads Presentation with Slides |
| UC-008: End Presentation Session | PresentationSession, PresentationHistory | Session creates History record |
| UC-009: Pause/Resume Gesture Recognition | PresentationSession, UserSettings | Session toggles recognition state |
| UC-010: Position Camera for Optimal Tracking | CameraFeed, HandLandmarks, UserSettings | Camera captures HandLandmarks for validation |
| UC-011: Calibrate Camera Position | User, CalibrationData, GestureDefinition, Gesture | User performs gestures → creates CalibrationData |
| UC-012: Receive Position Feedback | CameraFeed, HandLandmarks | Camera monitors landmark confidence |
| UC-013: Adjust Camera Visibility Settings | UserSettings, PresentationSession | Settings control camera display |
| UC-014: Customize Enabled Gestures | UserSettings, GestureDefinition | Settings enable/disable gestures |
| UC-015: Create Custom Gestures | User, CustomGesture, TrainingData, GestureModel | User trains CustomGesture with TrainingData |
| UC-016: Train Personal Gesture Model | User, CustomGesture, GestureModel | User creates personalized model |
| UC-017: Contribute Data to System Improvement | User, TrainingData, UserSettings, GestureModel | User contributes TrainingData for model improvement |
| UC-018: Create User Account | User, UserSettings | New User with default UserSettings |
| UC-019: Log In to Account | User | User authentication |
| UC-020: Configure Presentation Settings | User, UserSettings | User updates UserSettings |
| UC-021: Save Preferences Across Sessions | UserSettings | Settings persistence |
| UC-022: View Gesture Help/Tutorial | User, GestureDefinition | User learns GestureDefinitions |
| UC-023: Enable Easter Eggs | User, UserSettings, Gesture | Special gestures unlock features |
| UC-024: Share Presentation Link | PresentationSession, AudienceMember | Session shareable with AudienceMembers |
| UC-025: Record Presentation | PresentationSession, PresentationHistory | Session recorded to History |
| UC-026: Access Presentation History | User, PresentationHistory | User views past sessions |

### Entity Lifecycle Coverage

Each domain entity should have use cases covering its lifecycle:

**User Entity:**
- Create: UC-018 (Create Account)
- Read: UC-019 (Login), UC-026 (View History)
- Update: UC-020 (Configure Settings)
- Delete: Not yet defined (Future: UC-037 Delete Account)

**Presentation Entity:**
- Create: UC-007 (Upload Presentation)
- Read: UC-006 (Start Session)
- Update: Future: UC-038 Edit Presentation
- Delete: Future: UC-039 Delete Presentation

**PresentationSession Entity:**
- Create: UC-006 (Start Session)
- Read: UC-001-005 (Active session operations)
- Update: UC-009 (Pause/Resume), UC-001 (Navigate)
- Delete: UC-008 (End Session)

**Gesture Entity:**
- Create: UC-001-005 (Gesture detection)
- Read: Implicit in all gesture use cases
- Update: Not applicable (immutable once detected)
- Delete: Automatic cleanup after session

**CustomGesture Entity:**
- Create: UC-015 (Create Custom Gesture)
- Read: UC-014 (View enabled gestures)
- Update: Future: UC-040 Retrain Custom Gesture
- Delete: UC-014 (Disable gesture)

**CalibrationData Entity:**
- Create: UC-011 (Calibrate)
- Read: UC-011 (View calibration results)
- Update: UC-011 (Re-calibrate)
- Delete: Future: UC-041 Reset Calibration

---

## Success Metrics

Each use case should be measured against:
- **Completion Rate**: % of users who successfully complete the use case
- **Time to Complete**: Average time from start to successful completion
- **Error Rate**: % of attempts that result in errors or failures
- **User Satisfaction**: Post-interaction rating (1-5 scale)
- **Retry Rate**: % of users who have to retry the use case

**Target Metrics for Core Use Cases:**
- UC-001 (Navigate Slides): >95% success rate, <200ms latency
- UC-006 (Start Presentation): >90% completion, <3 minutes time
- UC-010 (Position Camera): >85% success, <1 minute time
- UC-011 (Calibrate Camera): >80% completion, <2 minutes time

---

## Revision History

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.0 | 2025-11-18 | Initial use cases document | Team 22 |

---

## References
- **Domain Model Document (domain_model.md)** - Entity definitions and relationships
- **User Stories Document (user_stories.md)** - Agile user stories
- MediaPipe Documentation: https://google.github.io/mediapipe/
- LSTM Gesture Recognition Research
- Project README.md
