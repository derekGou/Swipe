# Sprint Retrospectives

**Project:** Swipe - Gesture-Controlled Presentation System
**Team:** SE101 Team 22
**Duration:** 6 Sprints (Nov - Dec 2025)

---

## Sprint 1: Research & Foundation

**Sprint Goal:** Research and alignment on technical approach

### What Went Well

In Sprint 1, our focus was on research and alignment. We explored existing gesture-recognition solutions, evaluated tools such as MediaPipe and OpenCV, and investigated different approaches for a web-based slideshow. This gave us a shared understanding of the problem space and the options available.

**Key Achievements:**
- Evaluated MediaPipe Holistic vs OpenCV for hand tracking
- Researched LSTM vs CNN architectures for temporal gesture recognition
- Explored web-based slideshow frameworks
- Established shared understanding of technical requirements
- Created project charter and initial requirements documentation

### Reflections on Process

From a process perspective, this sprint did what it needed to do: reduce uncertainty and give us a clear direction for the stack and architecture. There are no major changes we would make in hindsight; investing time up front in research clearly paid off in later sprints.

**Takeaway:** Early research investment reduced technical risk in later sprints.

---

## Sprint 2: First Prototype & Pipeline Setup

**Sprint Goal:** Turn research into working prototype

### What Went Well

Sprint 2 was about turning research into a first working prototype. We implemented an initial PDF viewer and began setting up the gesture-model training pipeline. The team also informally split into front-end and ML subteams, which helped parallelize the work.

**Key Achievements:**
- Built proof-of-concept PDF viewer
- Set up gesture-model training pipeline
- Established front-end and ML subteams for parallel work
- Collected initial training data samples
- Defined gesture set (swipe left, swipe right, zoom, pan, etc.)

### What Didn't Go Well

However, we made one important process mistake: the POC PDF viewer was built using the wrong framework. When we later committed to Next.js, a lot of this code had to be rewritten. This highlighted a gap in alignment on the tech stack.

**Impact:** Significant rework required in Sprint 3 to migrate to Next.js.

### Process Improvement

Going forward, we would ensure that major technology decisions are confirmed by the whole team early in the sprint and documented clearly, so that no one starts building in a direction we will later discard.

**Action Taken:** Established clearer tech-stack decision process with team-wide sign-off.

---

## Sprint 3: Data Collection & Migration

**Sprint Goal:** Establish full training dataset and migrate to Next.js

### What Went Well

Sprint 3 focused heavily on data collection and establishing our first full dataset for gesture training. Team members spent significant time in front of the camera performing gestures, and we wired this into our training pipeline. We also began migrating the viewer into the new Next.js app structure.

**Key Achievements:**
- Collected 30+ samples per gesture type
- Migrated PDF viewer to Next.js framework
- Integrated MediaPipe hand tracking successfully
- Created `collect_data_selective.py` for efficient data gathering
- Established consistent data collection environment (lighting, distance)

### Reflections on Process

Process-wise, this sprint was straightforward: we executed the plan and produced the data we needed. If anything, the main learning was that manual data collection is time-consuming and can easily become a bottleneck, which motivated us to think about automation in the next sprint.

**Takeaway:** Manual processes that don't scale should be automated early.

---

## Sprint 4: Automation & Design Refinement

**Sprint Goal:** Tackle data bottleneck and refine UI/UX

### What Went Well

In Sprint 4, we specifically tackled the data bottleneck. We designed and implemented a new video recording and data-tracking tool that dramatically increased our collection rate and made the process easier for a single person to run. On the front end, we also refined the design and layout to move closer to the final look of Swipe.

**Key Achievements:**
- Built automated video recording and data-tracking tool
- Dramatically increased data collection rate (3-5x faster)
- Refined UI design and layout for professional appearance
- Implemented camera positioning guide with visual feedback
- Reached 60+ samples per gesture

### Process Highlight

This sprint stands out as a high point in terms of process improvement. We were forced to think outside the box, and the new data tooling is a direct result of that mindset. It demonstrated the value of stepping back from "just collect more data" and instead improving the system that supports the work.

**Key Learning:** Sometimes the best way to solve a problem is to improve the tools rather than working harder with inefficient ones.

---

## Sprint 5: Model Experimentation & Feature Completion

**Sprint Goal:** Train and evaluate models, complete core features

### What Went Well

Sprint 5 was focused on experimentation and integration. We trained two different models using our expanded dataset, evaluated their performance, and chose the better one as our main model. We also completed most of the remaining core features in the Next.js PDF viewer to prepare for full integration.

**Key Achievements:**
- Trained dual-model architecture (navigation + zoomed modes)
- Evaluated model performance: achieved 90%+ accuracy
- Completed core PDF viewer features (upload, navigation, dual-window mode)
- Implemented motion validation to reduce false positives
- Added temporal smoothing for stable gesture detection

### Reflections on Process

From a process perspective, this sprint went according to plan: we explored alternatives but converged on a single model in time. There are not many changes we would make here; the structured experimentation helped us avoid over-committing to a weaker model.

**Takeaway:** Structured experimentation with clear evaluation criteria leads to better decisions.

---

## Sprint 6: Integration & Polish

**Sprint Goal:** Integrate all components and polish for demo

### What Went Well

Sprint 6 was the final push to integrate everything and polish the product. We wired the ML model into the Next.js app, fixed issues such as slide flickering, and made design adjustments like the navbar, footer, and smoother training section. This sprint was intense because we needed all parts to work together reliably by the end of the week.

**Key Achievements:**
- Integrated TensorFlow.js ML model with React frontend
- Fixed slide flickering and performance issues
- Completed navbar, footer, and UI polish
- Created demo video (2:15 minutes, professional quality)
- Generated BTS training visualization for B-roll
- Deployed to production on Vercel
- Achieved <200ms gesture detection latency

### What Could Have Been Better

In hindsight, the deadline felt tight. Some work that landed in Sprint 6—particularly integration and polish—could have been spread into earlier sprints to reduce risk and pressure. A more even distribution of integration tasks across Sprints 4 and 5 would likely have made the final sprint more relaxed.

**Process Improvement:** Incremental integration throughout development reduces end-sprint pressure.

### Final Result

That said, we are happy that we were able to deliver a cohesive, well-working MVP despite the time constraints.

---

## Overall Project Retrospective

### Final Reflections

Overall, we are proud of what we achieved in just six weeks, especially given our busy schedules. Each sprint built meaningfully on the previous one: early research, first prototypes, improved data collection, model experimentation, and final integration. While there are areas we would smooth out—such as earlier tech-stack alignment and more balanced workload across sprints—the process led us to a strong final result and gave us valuable experience working as an agile team on a complex, end-to-end project.

---

## Key Learnings

### Technical Learnings

1. **Data Quality Over Quantity**
   - Better to have 30 high-quality consistent samples than 100 inconsistent ones
   - Proper lighting and positioning guidance is critical

2. **Motion Validation is Essential**
   - Static position thresholds aren't enough for gesture recognition
   - Directional motion and velocity provide crucial signal

3. **Dual-Model Architecture**
   - Different contexts (navigation vs zoomed) benefit from specialized models
   - Model switching based on state improves overall accuracy

4. **Browser-Based ML Works**
   - TensorFlow.js can run LSTM models efficiently in browser
   - Achieved <200ms latency with 30 FPS processing

### Process Learnings

1. **Early Research Pays Off**
   - Time invested in Sprint 1 reduced uncertainty in later sprints
   - Clear technical direction prevented costly pivots

2. **Team-Wide Tech Stack Decisions**
   - Major framework choices must involve entire team
   - Document decisions clearly to prevent rework

3. **Automate Bottlenecks Early**
   - Manual processes that don't scale should trigger automation work
   - Tool building is often the best use of time

4. **Incremental Integration**
   - Waiting until final sprint for integration creates risk
   - Continuous integration throughout sprints is less stressful

5. **Structured Experimentation**
   - Clear evaluation criteria help make better model choices
   - Time-boxed experiments prevent analysis paralysis

---

## Sprint Velocity & Progress

```
Sprint 1: Research & Foundation     ███░░░░░░░  30%
Sprint 2: First Prototype          ██████░░░░  60%
Sprint 3: Data Collection          ████████░░  75%
Sprint 4: Automation               ████████░░  80%
Sprint 5: Model Selection          █████████░  90%
Sprint 6: Integration & Polish     ██████████ 100%
```

**Trend:** Steady progress with velocity increasing as team gained familiarity with tools and workflow.

---

## Final Metrics

| Metric | Target | Achieved | Status |
|--------|--------|----------|--------|
| **Gesture Accuracy** | >90% | 90-95% | ✅ Exceeded |
| **Response Time** | <200ms | ~150ms | ✅ Exceeded |
| **User Stories** | 100% Must-Have | 100% | ✅ Complete |
| **Test Coverage** | >70% | 73.37% | ✅ Exceeded |
| **Deployment** | Production | Vercel | ✅ Complete |
| **Demo Video** | 2-4 min | 2:15 | ✅ Complete |

---

## What We Would Do Differently

1. **Confirm tech stack with entire team before Sprint 2**
   - Would have avoided PDF viewer rework
   - Lesson: Major decisions need team-wide buy-in

2. **Start integration earlier (Sprint 4-5 instead of Sprint 6)**
   - Would have reduced final sprint pressure
   - Lesson: Incremental integration is less risky

3. **Build data collection tools in Sprint 2**
   - Would have accelerated data gathering
   - Lesson: Automate bottlenecks as soon as they're identified

4. **Better time estimates for documentation and video**
   - Both took longer than expected
   - Lesson: Creative/polish work is hard to estimate

---

## What We Would Keep

1. **Front-loaded research (Sprint 1)**
   - Reduced uncertainty and technical risk
   - Set clear direction for entire project

2. **Informal team splitting (front-end + ML)**
   - Enabled parallel work effectively
   - Maintained communication through regular syncs

3. **Structured model experimentation (Sprint 5)**
   - Clear criteria prevented endless tweaking
   - Converged on best solution efficiently

4. **Willingness to improve tooling (Sprint 4)**
   - Data collection automation was high-leverage work
   - Demonstrated good engineering judgment

---

## Conclusion

The Swipe project successfully delivered a functional gesture-controlled presentation system in six weeks. Through iterative development, smart scope management, and effective team collaboration, we achieved all technical targets and delivered a production-ready MVP.

Our agile process evolved throughout the project: we learned from mistakes (tech stack misalignment in Sprint 2), made smart process improvements (automation in Sprint 4), and maintained focus on delivering a working product despite time constraints.

The team demonstrated strong technical skills, adaptability, and collaboration. We built a complex ML-powered application from scratch, integrating computer vision, neural networks, and modern web technologies into a cohesive user experience.

**Final Status:** ✅ **Production Ready - All Requirements Met**

---

**Document Version:** 2.0
**Last Updated:** 2025-12-19
**Prepared By:** SE101 Team 22
**Project Duration:** 6 weeks (Nov - Dec 2025)
**Total Sprints:** 6
