# SnapLink: System Architecture Design

## 1. Project Philosophy

SnapLink is designed to solve "Interaction Friction" in digital media. It
transforms visual information (screenshots) into interactive "Note Cards" using
a combination of Computer Vision and Generative AI.

To align with **Sony/PlayStation** engineering standards, the system follows a
**Separation of Concerns** principle through a Microservices architecture.

---

## 2. The Three Pillars

### A. The Client: Native iOS (SwiftUI + UIKit)

- **Frameworks:** **SwiftUI** for new features, with **UIKit** interoperability
  (using `UIHostingController`) for legacy integration.
- **Concurrency:** **Swift Structured Concurrency** (`async/await`, `Tasks`,
  `Actors`) to replace legacy GCD/Completion handlers.
- **Persistence (The Offline Pillar):**
  - **SwiftData / SQLite:** Local storage of Snaps to support **Offline-First**
    workflows.
  - **Sync Engine:** A custom background service to sync local local changes to
    the cloud when connectivity is restored.
- **Data Fetching:** **GraphQL (Apollo)** for flexible queries and **Apollo
  SQLite Cache** for offline state.
- **Media & UX:** **KingFisher** for caching and **CoreLocation** for geotagging
  site visits.

### B. The Orchestrator: API Gateway (NestJS + PHP Context)

- **Role:** While we use NestJS for our modern gateway, we architect our data to
  be "PHP-Friendly" (MySQL/AWS S3 compatible) to align with existing enterprise
  backends.
- **Storage:** **AWS S3** for secure, scalable image hosting of screenshot
  high-resolution assets.

### C. The Intelligence: Vision Service (Python / FastAPI)

- **Responsibility:** Gemini 1.5 Flash integration via an internal high-speed
  bridge.

---

## 3. High-Priority Engineering Sprints (Interview Focus)

1. **Structured Concurrency Pattern:** Implementing `actor`-based state
   management to prevent "Data Races"—a common issue in 10-year-old apps.
2. **Offline-to-Cloud Sync:** Using a "Reachability" monitor to trigger AI
   processing only when the network is stable, ensuring no data loss.
3. **Legacy Bridge:** Creating a `UIViewRepresentable` wrapper to show how our
   modern Vision components can live inside a 10-year-old UIKit storyboard app.

---

## 3. The "Intelligent Note" Pipeline

This is the heart of your idea. How do we get from a picture to a "Careers Deep
Link"?

1. **Extraction:** The Python service sends the image to **Gemini 1.5 Flash**.
2. **Contextual Prompting:** We use a "System Prompt" to tell Gemini: _"You are
   a Link Architect. Find all companies in this image. For each, find their
   Careers page URL and return it in a JSON format."_
3. **Structured Response:** Gemini returns data like this:
   `{"company": "Naughty Dog", "link": "naughtydog.com/careers", "type": "job_site"}`
4. **Interface Mapping:** The iPhone app receives this JSON and knows to draw a
   "Job" icon and a "Visit Site" button.

---

## 4. Scalability & Learning Goals

As we build, we will focus on:

- **Async Programming:** Keeping the UI smooth while the cloud is "thinking."
- **API Design:** Learning how to write "RESTful" endpoints.
- **Environment Management:** Learning how to keep secrets (like API Keys) safe
  using `.env` files.
