# Stratify AI
### Intelligent Exam Preparation & Decision Support System

Stratify AI is an intelligent, goal-oriented exam preparation assistant designed to help university students plan their studies, identify preparation gaps, prioritize topics and improve exam readiness.

Instead of following a fixed timetable, the system analyzes individual topic progress, difficulty, importance, confidence levels and upcoming exam dates to generate adaptive study recommendations.

---

## Problem Statement

Students often struggle to decide:
- Which topic should they study first?
- How should they distribute their available study time?
- Which topics require more attention?
- When should previously studied topics be revised?
- How prepared are they for upcoming examinations?

Stratify AI addresses these challenges through an intelligent decision-support approach.

## Key Features

- **Preparation Dashboard:** View overall readiness, subject progress and upcoming examinations.
- **Subject Management:** Add subjects, examination dates and daily available study hours.
- **Topic Tracking:** Track topic importance, difficulty, confidence and completion.
- **Intelligent Study Recommendations:** Automatically prioritize topics based on multiple factors.
- **Daily Study Planner:** Generate a personalized study plan based on available time.
- **Revision Centre:** Identify revision requirements and schedule future revisions.
- **Study Analytics:** Monitor study duration, sessions and preparation progress.
- **Explainable Recommendations:** Understand why a topic has been prioritized.

## AI Techniques Used

Stratify AI incorporates concepts from Artificial Intelligence:

| AI Concept | Application |
|---|---|
| Goal-Based Agent | Works towards improving exam readiness |
| Means–Ends Analysis | Identifies gaps between current and desired preparation |
| Heuristic Search / Ranking | Prioritizes topics using importance, difficulty, confidence and urgency |
| Rule-Based Reasoning | Applies IF–THEN rules to identify preparation needs |
| Forward Chaining | Uses available topic information to derive study recommendations |

### Intelligent Prioritization

The recommendation engine considers:

- Topic importance
- Topic difficulty
- Student confidence
- Completion percentage
- Exam urgency
- Revision requirements

These factors contribute to a priority score used to rank study tasks.

## System Architecture

```mermaid
flowchart TD
    A[Student] --> B[Streamlit User Interface]
    B --> C[Subject and Topic Data]
    C --> D[SQLite Database]
    C --> E[AI Reasoning Engine]
    E --> F[Heuristic Prioritization]
    E --> G[Rule-Based Insights]
    E --> H[Means-Ends Analysis]
    F --> I[Study Recommendations]
    G --> I
    H --> I
    I --> J[Daily Study Plan]
    I --> K[Revision Suggestions]
    I --> L[Readiness Analytics]
    J --> B
    K --> B
    L --> B
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive user interface |
| SQLite | Local data storage |
| Pandas | Data processing |
| Matplotlib | Data visualization |
| Git & GitHub | Version control |

## Project Structure

```text
Stratify_AI/
│
├── app.py
├── engine.py
├── db.py
├── requirements.txt
├── README.md
└── .gitignore
```

- `app.py` – Main Streamlit application and dashboard.
- `engine.py` – AI reasoning, prioritization and recommendation logic.
- `db.py` – Database operations and data management.
- `requirements.txt` – Python dependencies.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/damanpreetkaur-coder/Stratify-AI.git
```

### 2. Navigate to the project directory

```bash
cd Stratify-AI
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser at:

`http://localhost:8501`

## Future Scope

- Machine learning-based prediction of examination readiness.
- Adaptive recommendations using historical study performance.
- Personalized revision optimization.
- Performance trend analysis.
- More advanced intelligent scheduling algorithms.

## Project Status

Currently developed as a local, interactive academic project prototype.

## Contributors

Developed as a collaborative academic project by a team of three students.

---

**Stratify AI — Study Smarter. Prioritize Better. Prepare Confidently.**
