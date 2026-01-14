# Weekly Log — Team 8

**Week:** 4 / **Dates:** 1/12-2025 --> 5/12-2025

**Prepared by:** Fredrik

**Links:** GitLab board | Repo | Drive folder | This week’s meeting notes

> **How to use:** Duplicate this document each week. Fill sections during Monday planning and update on Friday. Keep links to issues/MRs instead of long text.

* Monday meeting notes: [Link here](https://docs.google.com/document/d/1QjJ-JLG1wE98Qi5TvTGQGGH2d0WwtTTXhBE8ymKVIR0/edit?tab=t.0)
* Friday meeting notes: [Link here](https://docs.google.com/document/d/1YiqgCBbjv7vr2pESaOfa8IV42wcmHbfdla16khJQA-I/edit?tab=t.0#heading=h.dy5rt5me2llp)

---

## 1) Attendance

| Meeting      | Date       | Erik | Fredrik | Martin | Mohamed | Nadman | Vaibhav | Note‑taker |
| ------------ |------------| ---- | ------- | ------ | ------- | ------ | ------- | ---------- |
| Monday 13:00 | DD/MM-YYYY |  P       |      P   |     P   |   P      |    P    |    P    |        Erik    |
| Friday 11:00 | DD/MM-YYYY |   P   |    P    |   P     |    P     |   P     |    P     |      Vaibhav      |

*Mark **"P"** for present or **“A”** if absent.*

---

## 2) Weekly Plan (tasks and owners)

| Issue (Link) | Task summary | Owner(s) | Pairing (Solo/Pair) | Target date | Status |
|--------------| ------------ | -------- | ------------------- |-------------|--------|
|      #27     | Connect ML backend to Travel-Planner frontend             |     Fredrik     |                     |      2/12-2025       |   D     |
|      #28     |  Add notifications information  |  Martin        |                     |  8/12-2025           |   D     |
|      #32     |  Fix the pipeline for deploying kubernetes            |  Nadman        |                     |   8/12-2025          |   D     |
|      #33        |   Change database to postgres container           |    Martin      |                    |  8/12-2025           |  D      |
|      #29        |  Connect ML algorithm with frontend            |     Fredrik    |         Vaibhav            | 8/12-2025            |   IP     |
|      #31        |  Create postman tests            |   Mohamed       |                     |   8/12-2025          |   IP     |
|      #34        |  Create Figma prototype            |  Vaibhav        |                     |    8/12-2025         |   D     |
|      #35        |  Add requirements and traceability            |  Martin        |                     | 8/12-2025            |   IP     |
|      #36        |  Create unit tests            |    Erik      |                     |  8/12-2025           |     IP   |
|      #37        |  Deploy remaining services            |    Nadman      |     Martin                |  8/12-2025           |  D      |

**Status Legend**: NS = Not started, IP = In progress, D = Done, B = Blocked

## 3) Progress Tracker

| Key   | Requirement                                  | Status  | Notes / Next step | Owner |
| ----- |----------------------------------------------|---------|-------------------|-------|
| **A** | Data stored (SQLite)                         |  IP       |      Connect whole project together             |   Martin    |
| **B** | Pipeline + model saved                       |  IP      |   Connect whole project together                |  Erik     |
| **C** | Pipeline and data tests                      |  IP       |   Connect whole project together                | Erik & Mohamed      |
| **D** | End‑user UI                                  |   IP      |    Connect whole project together               | Fredrik & Vaibhav      |
| **E** | Retraining mechanism + versioning            |    IP     |   Connect whole project together                |  Mohamed & Vaibhav     |
| **F** | Admin UI                                     |    IP     |    Connect whole project together               |  Vaibhav & Mohamed     |
| **G** | Deployment (Docker + Kubernetes)             |    IP     |    Connect whole project together               | Nadman & Martin      |
| **H** | Advanced AI functionality (XGBoost)                   | IP |   Connect whole project together                |  Vaibhav & Mohamed     |

**Status Legend**: NS = Not started, IP = In progress, D = Done, B = Blocked

---

## 4) Demo‑readiness Check

* **Demoable right now?** Each part demoable seperate, not as a whole.

---

## 5) Individual Contributions (1–2 lines each + links)

* **Erik:** Began work on unit tests for the data pipeline, laying the groundwork for better reliability and regression detection.
* **Fredrik:** Delivered the SL bus table script and integrated it with the travel-planner frontend, enabling correct ground-truth lookup for specific trips.
* **Martin:** Implemented postgres.yaml, notification-service.yaml, and polling-service.yaml, and drove the notification feature and DB-per-service architecture forward.
* **Mohamed:** Committed to driving the Postman testing work forward so the API can be validated automatically.
* **Nadman:** Improved the CI/CD flow by adding the “v.” tag rule for deploys and fixing pipeline issues so Kubernetes deployments work smoothly.
* **Vaibhav:** Delivered the Figma prototype and pushed the frontend toward a more polished, Tailwind-based UI while coordinating on ML integration.





---