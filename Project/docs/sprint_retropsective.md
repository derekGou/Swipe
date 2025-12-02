### **Sprint Retrospectives: Reflections on Process and Improvements**

#### **Sprint 1**

In Sprint 1, our focus was on research and alignment. We explored existing gesture-recognition solutions, evaluated tools such as MediaPipe and OpenCV, and investigated different approaches for a web-based slideshow. This gave us a shared understanding of the problem space and the options available.

From a process perspective, this sprint did what it needed to do: reduce uncertainty and give us a clear direction for the stack and architecture. There are no major changes we would make in hindsight; investing time up front in research clearly paid off in later sprints.

---

#### **Sprint 2**

Sprint 2 was about turning research into a first working prototype. We implemented an initial PDF viewer and began setting up the gesture-model training pipeline. The team also informally split into front-end and ML subteams, which helped parallelize the work.

However, we made one important process mistake: the POC PDF viewer was built using the wrong framework. When we later committed to Next.js, a lot of this code had to be rewritten. This highlighted a gap in alignment on the tech stack. Going forward, we would ensure that major technology decisions are confirmed by the whole team early in the sprint and documented clearly, so that no one starts building in a direction we will later discard.

---

#### **Sprint 3**

Sprint 3 focused heavily on data collection and establishing our first full dataset for gesture training. Team members spent significant time in front of the camera performing gestures, and we wired this into our training pipeline. We also began migrating the viewer into the new Next.js app structure.

Process-wise, this sprint was straightforward: we executed the plan and produced the data we needed. If anything, the main learning was that manual data collection is time-consuming and can easily become a bottleneck, which motivated us to think about automation in the next sprint.

---

#### **Sprint 4**

In Sprint 4, we specifically tackled the data bottleneck. We designed and implemented a new video recording and data-tracking tool that dramatically increased our collection rate and made the process easier for a single person to run. On the front end, we also refined the design and layout to move closer to the final look of Swipe.

This sprint stands out as a high point in terms of process improvement. We were forced to think outside the box, and the new data tooling is a direct result of that mindset. It demonstrated the value of stepping back from “just collect more data” and instead improving the system that supports the work.

---

#### **Sprint 5**

Sprint 5 was focused on experimentation and integration. We trained two different models using our expanded dataset, evaluated their performance, and chose the better one as our main model. We also completed most of the remaining core features in the Next.js PDF viewer to prepare for full integration.

From a process perspective, this sprint went according to plan: we explored alternatives but converged on a single model in time. There are not many changes we would make here; the structured experimentation helped us avoid over-committing to a weaker model.

---

#### **Sprint 6**

Sprint 6 was the final push to integrate everything and polish the product. We wired the ML model into the Next.js app, fixed issues such as slide flickering, and made design adjustments like the navbar, footer, and smoother training section. This sprint was intense because we needed all parts to work together reliably by the end of the week.

In hindsight, the deadline felt tight. Some work that landed in Sprint 6—particularly integration and polish—could have been spread into earlier sprints to reduce risk and pressure. A more even distribution of integration tasks across Sprints 4 and 5 would likely have made the final sprint more relaxed. That said, we are happy that we were able to deliver a cohesive, well-working MVP despite the time constraints.

---

#### **Final Reflections**

Overall, we are proud of what we achieved in just six weeks, especially given our busy schedules. Each sprint built meaningfully on the previous one: early research, first prototypes, improved data collection, model experimentation, and final integration. While there are areas we would smooth out—such as earlier tech-stack alignment and more balanced workload across sprints—the process led us to a strong final result and gave us valuable experience working as an agile team on a complex, end-to-end project.
