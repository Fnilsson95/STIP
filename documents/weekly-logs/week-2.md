# Weekly Log — Team 8

**Week:** 2 / **Dates:** 17/11-2025 --> 21/11-2025

**Prepared by:** @mohamedt

**Links:** GitLab board | Repo | Drive folder | This week’s meeting notes

Monday's Notes: [(Link Here)](https://docs.google.com/document/d/1WBKdc0RRBUv3MsJJo30r6mWtlFHNikqI0iWshwrv36o/edit?usp=sharing)
Friday's Notes: [(Link Here)](https://docs.google.com/document/d/1FTnJRjEBUDamOKv4J50B2FG-YS2mzjYurjLAFVT3tEA/edit?tab=t.0)

> **How to use:** Duplicate this document each week. Fill sections during Monday planning and update on Friday. Keep links to issues/MRs instead of long text.

---

## 1) Attendance

| Meeting      | Date       | Erik | Fredrik | Martin | Taha | Nadman | Vaibhav | Note‑taker |
| ------------ |------------| ---- | ------- | ------ | ------- | ------ | ------- | ---------- |
| Monday 12:15 | 17/11/2025 |    P  |    P     |   P     |  P       |   P     |    P     |      Taha      |
| Friday 11:00 | 21/11-2025 |    P  |    P     |   P     |  P       |   P     |    P     |     Martin       |

*Mark **"P"** for present or **“A”** if absent.*

---

## 2) Weekly Plan (tasks and owners)

| Issue (Link) | Task summary | Owner(s) | Pairing (Solo/Pair) | Target date | Status      |
|--------------| ------------ | -------- | ------------------- | ----------- |-------------|
|       [#4](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/4)       |        System architecture      |    @nadman      | Solo                    |    17/11         | Done        |
|      [#5](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/5)        |     Script to fetch data         |    @marlidg, @fnilsson      |      Pair               |      18/11       | Done        |
|      [#6](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/6)        |      Script to download data        |  @fnilsson, @marlidg        |   Pair                  |    18/11         | Done        |
|      [#7](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/7)        |      Setup SQLite in GitLab        |   @mohamedt       |      Solo               |    18/11         | Done        |
|      [#8](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/8)        |        Setup frontend      |    @mohamedt      |           Solo          |       18/11      | Done        |
|      [#9](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/9)        |       Clean data       |     @eriknis, @nadman     |     Pair                |    19/11         | Done        |
|      [#10](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/10)        |       Feature select data       |   @puram, @mohamedt       |   Pair                  |      19/11       | Done |
|      [#11](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/11)        |       Create prediction-based basic model       |   @nadman       |        Solo             |    20/11         | Done |
|      [#12](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/12)        |       Assignment 1 Report       |   @eriknis       |     Solo                |    20/11         | Done |
|      [#13](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/13)        |       Update weekly logs       |   @fnilsson       |     Solo                |    20/11         | Done |
|      [#14](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/14)        |        User registration (backend)       |   @marlidg       |     Solo                |    23/11         | Done |
|      [#15](https://git.chalmers.se/courses/dit826/2025/team8/-/issues/15)        |       User registration (frontend)       |   @fnilsson       |     Solo                |    23/11         | Done |


---

## 3) Progress Tracker

| Key   | Requirement                                     | Status                     | Notes / Next step                                                                                           | Owner |
| ----- |-------------------------------------------------| -------------------------- | ----------------------------------------------------------------------------------------------------------- | ----- |
| **A** | Data stored (SQLite)                            | Semi-completed |  Our data is too big to be stored in GitLab, so we might move to a cloud database instead                                                                                                         |  @mohamedt     |
| **B** | Pipeline + model saved                          | Prototype done, IP |         Created toy-model required for Assignment 1                                                                                                    |  @mohamedt, @eriknis, @nadman, @puram, @fnilsson, @marlidg     |
| **C** | Pipeline and **data tests**                     | Blocked |                                                                                                             |       |
| **D** | End‑user UI                                     | IP |                                                                                                             |   @eriknis, @marlidg    |
| **E** | Retraining mechanism + versioning               | Blocked |                                                                                                             |       |
| **F** | Admin UI                                        | Blocked |                                                                                                             |       |
| **G** | Deployment (Docker + Kubernetes)                | Blocked |                                                                                                             |       |
| **H** | Advanced AI functionality | **TBD**                    |  |       |

Legend: NS = Not started, IP = In progress.

---


## 4) Demo‑readiness Check

* **Demoable right now?** **Yes**
* **How to run (1 line):** python stip_backend/ml/ml.py
* **Link to steps/script:**  [Read PIPELINE_USAGE.md](https://git.chalmers.se/courses/dit826/2025/team8/-/blob/main/stip_backend/data/scripts/PIPELINE_USAGE.md?ref_type=heads)
then follow steps at [ml_pipeline.md](https://git.chalmers.se/courses/dit826/2025/team8/-/blob/main/stip_backend/ml/ml_pipeline.md?ref_type=heads)


---

