# Weekly Log — Team 8

**Week:** 5 / **Dates:** 8/12-2025 --> 12/12-2025

**Prepared by:** Fredrik Nilsson

**Links:** GitLab board | Repo | Drive folder | This week’s meeting notes

Monday meeting notes: [Link here](https://docs.google.com/document/d/1CsQt4AgVnNj6IdSWO1WriiSoIx5Pz9OeKKDY3zIqz5I/edit?tab=t.0) <br/>
Friday meeting notes: [Link here](https://docs.google.com/document/d/1fFaMUJuuYpxaxKWR4CghewY3GSdX2uP15HKdZEFfllo/edit?tab=t.0)

> **How to use:** Duplicate this document each week. Fill sections during Monday planning and update on Friday. Keep links to issues/MRs instead of long text.

---

## 1) Attendance

| Meeting      | Date       | Erik | Fredrik | Martin | Mohamed | Nadman        | Vaibhav | Note‑taker |
| ------------ |------------|------|---------|--------|---------|---------------|---------|------------|
| Monday 13:00 | 8/12-2025 | P    | P       | P      | P       | P             | P       | Fredrik    |
| Friday 11:00 | 12/12-2025 | P    | P       | P      | P       | A (Justified) | P       | Fredrik    |

*Mark **"P"** for present or **“A”** if absent.*

---

## 2) Weekly Plan (tasks and owners)

| Issue (Link) | Task summary                                  | Owner(s) | Pairing (Solo/Pair) | Target date | Status |
|--------------|-----------------------------------------------|----------| ------------------- |-------------|--------|
| #29          | Connect ML Algorithm with frontend            | Fredrik  |       Vaibhav              | 12/12-25    | D      |
| #31          | Create Postman tests                          | Mohamed  |                     | 12/12-25    | IP     |
| #34          | Create Figma prototype                        | Vaibhav  |                     | 12/12-25    | IP     |
| #35          | Add requirements and traceability             | Martin   |                     | 12/12-25    | IP     |
| #36          | Create Unit tests                             | Erik     |   Nadman                  | 12/12-25    | IP     |
| #30          | Polish Gitlab                                 | TBD      |                     | 12/12-25    | NS     |
| #39          | Change explicit database interaction          | Martin   |                     | 12/12-25    | D      |
| #42          | Create end-user functionality to search dates | Fredrik  |                     | 12/12-25    | D      |
| #43          | Deploy frontend                               | Martin   |                     | 12/12-25    | D      |
| #33          | Change database to postgres                   | Martin   |                     | 12/12-25    | D      |
| #32          | Fix pipeline for deploying kubernetes         | Martin   |                     | 12/12-25    | D      |
| #40          | Add frontend for saving routes                | Fredrik  |                     | 12/12-25    | IP     |

**Status Legend**: NS = Not started, IP = In progress, D = Done, B = Blocked

## 3) Progress Tracker

| Key   | Requirement                                  | Status | Notes / Next step | Developer(s)      |
| ----- |----------------------------------------------|--------|-------------------|-------------------|
| **A** | Data stored (SQLite)                         | IP     |      Needs to be connected with the whole system             |                   |
| **B** | Pipeline + model saved                       | IP     |    Needs to be connected with the whole system               |                   |
| **C** | Pipeline and data tests                      | IP     |    Needs to be connected with the whole system               |                   |
| **D** | End‑user UI                                  | IP     |   Needs to be connected with the whole system                | Fredrik & Vaibhav |
| **E** | Retraining mechanism + versioning            | IP     |   Needs to be connected with the whole system                |                   |
| **F** | Admin UI                                     | IP     |   Needs to be connected with the whole system                | Erik & Vaibhav    |
| **G** | Deployment (Docker + Kubernetes)             | D      |                   | Nadman & Martin   |
| **H** | Advanced AI functionality (XGBoost)                    | IP     | Needs to be connected with the whole system                  | Vaibhav & Mohamed |

**Status Legend**: NS = Not started, IP = In progress, D = Done, B = Blocked

---


## 4) Demo‑readiness Check

* **Demoable right now?** Demoable seperately but not as a whole system. Starting to become more ready as a cohesive product.


---

## 6) Individual Contributions (1–2 lines each + links)

* **Erik:** Continued developing and maintaining unit tests, ensuring compatibility with recent code changes and overall system stability.
* **Fredrik:** Implemented date-based search functionality and user features for saving favorite routes, trips, and lines, improving end-user experience.
* **Martin:** Worked on infrastructure and deployment work, including migrating the database to PostgreSQL, setting up Kubernetes, and deploying the frontend.
* **Mohamed:** Worked on creating and maintaining Postman tests to support API validation and integration testing.
* **Nadman:** Fixed the Kubernetes deployment pipeline and provided support despite being partially offline due to vacation.
* **Vaibhav:** Developed and integrated the new frontend, resolving UI functionality and preparing the application for final merges and full-system integration.

---
