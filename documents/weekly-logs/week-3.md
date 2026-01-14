# Weekly Log — Team 8

**Week:** 3 / **Dates:** 24/11-2025 --> 28/11-2025

**Prepared by:**

**Links:** GitLab board | Repo | Drive folder | This week’s meeting notes

Monday's Notes: ([Link Here](https://docs.google.com/document/d/1GyfAX2VvFICaUFb-es9IDEHqDMqtQQ0KLVXcoCVw2GE/edit?tab=t.0)) <br>
Friday's Notes: ([Link Here](https://docs.google.com/document/d/1TgDsDeEuxhKxPWmZjFV3SclbUgXa9Lzsvsh9ZY-YM6c/edit?tab=t.0))

> **How to use:** Duplicate this document each week. Fill sections during Monday planning and update on Friday. Keep links to issues/MRs instead of long text.

---

## 1) Attendance

| Meeting      | Date       | Erik | Fredrik | Martin | Mohamed | Nadman | Vaibhav | Note‑taker |
| ------------ |------------| ---- | ------- | ------ | ------- | ------ | ------- | ---------- |
| Monday 13:00 | 24/11-2025 |   P   |     P    |   P     |    P     |   P     |  P       |     P       |
| Friday 11:00 | 28/11-2025 |   A   |     P    |   P     |    P     |   P     |  P       |     P       |

*Mark **"P"** for present or **“A”** if absent.*

---

## 2) Weekly Plan (tasks and owners)

| Issue (Link)                                                                    | Task summary                                                         | Owner(s)       | Pairing (Solo/Pair) | Target date | Status |
|---------------------------------------------------------------------------------|----------------------------------------------------------------------|----------------|---------------------|-------------|--------|
| #17  | Implement ResRobot API                                               | Fredrik        |                     | 30/11-25    | D      |
| #16  | Implement Kubernetes for Auto Scaling                                | Nadman         |                     | 30/11-25    | D      |
| #19 | Update feature selection to new format                               | Martin         |                     | 30/11-25    | D      |
| #20 | Construct large dataset                                              | Martin         |                     | 30/11-25    | D      |
| #18 | Add XGBoost regressor                                                | Vaibhav | Mohamed             | 30/11-25    | D     |
| #22 | Add endpoint for downloading and processing new data                 | Erik           |                     | 30/11-25    | D     |
| #23 | Create new way of calculating historical average delay               | Martin         |                     | 30/11-25    | D      |
| #24 | Remove normalization from feature selected data                      | Martin         |                     | 30/11-25    | D      |
| #27 | Connect Travel Planner with ML pipeline to show expected delay       | Fredrik        | Nadman              | 30/11-25    | D     |


**Status Legend**: NS = Not started, IP = In progress, D = Done, B = Blocked

---

## 3) Progress Tracker

| Key   | Requirement                                     | Status                     | Notes / Next step                                                                                           | Owner |
| ----- |-------------------------------------------------| -------------------------- | ----------------------------------------------------------------------------------------------------------- | ----- |
| **A** | Data stored (SQLite)                            | D |  Our data is too big to be stored in SQLite in GitLab, so we might move to a cloud database instead                                                                                                         |  @mohamedt     |
| **B** | Pipeline + model saved                          | D |         Created toy-model required for Assignment 1                                                                                                    |  @mohamedt, @eriknis, @nadman, @puram, @fnilsson, @marlidg     |
| **C** | Pipeline and **data tests**                     | IP, NS |                      Currently implementing CI Pipeline                                                                                    |   @nadman    |
| **D** | End‑user UI                                     | IP |                     Sign-up and login UI made                                                                                        |   @eriknis, @marlidg    |
| **E** | Retraining mechanism + versioning               | IP |                                                                                                             |       |
| **F** | Admin UI                                        | IP |                                                                                                             |       |
| **G** | Deployment (Docker + Kubernetes)                | IP |                    Currently implementing Docker + Kubernetes                                                                                         |    @nadman   |
| **H** | Advanced AI functionality | **TBD**                    | NS |       |

**Status Legend**: NS = Not started, IP = In progress, D = Done, B = Blocked

---

## 4) Demo‑readiness Check

* **Demoable right now?** Partially (Not 100% connected for a good demo)

---

## 5) Individual Contributions (1–2 lines each + links)

* **Erik:** Developed the new endpoint for downloading and processing fresh data. Strengthened backend data ingestion and processing reliability.
* **Fredrik:** Implemented the ResRobot API and contributed to integrating the Travel Planner with the ML pipeline to surface expected delays. Supported collaborative work with Nadman on the integration task.
* **Martin:** Updated the feature selection to the new format, constructed the large dataset, created a new method for calculating historical average delay, and removed normalization from the selected features. Delivered multiple core data-pipeline improvements.
* **Mohamed:** Collaborated with Vaibhav on integrating the XGBoost regressor into the pipeline, supporting model development. Assisted with testing and implementation tasks.
* **Nadman:** Set up Kubernetes for auto-scaling and collaborated with Fredrik on connecting the Travel Planner to the ML pipeline. Ensured system scalability and smooth deployment readiness.
* **Vaibhav:** Added the XGBoost regressor to the ML pipeline and worked with Mohamed during implementation. Contributed to improving model capability and performance.


