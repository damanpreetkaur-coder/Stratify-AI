# Stratify AI — Starter Project

An AI-inspired exam preparation and decision-support prototype built with Python, Streamlit and SQLite.

## Features
- Subject and exam-date management
- Topic-wise progress, confidence, difficulty and importance
- Local SQLite storage
- Explainable heuristic topic prioritization
- IF–THEN rule insights inspired by forward chaining
- Dashboard and study strategy pages

## Run in VS Code (Windows)
1. Extract the ZIP and open the `stratify_ai` folder in VS Code.
2. Open Terminal.
3. Optional virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
4. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
5. Start:
   ```bash
   streamlit run app.py
   ```

## Suggested test
Create a subject called `Design and Analysis of Algorithms`, set an exam date about one week away, and add Greedy, Divide and Conquer, Dynamic Programming, Backtracking and Branch and Bound with different progress/confidence values. Open **Study Strategy**.

## Project structure
- `app.py`: Streamlit interface
- `db.py`: SQLite operations
- `engine.py`: prioritization and rule-based reasoning
- `requirements.txt`: dependencies

The priority score is a transparent heuristic, not a trained ML model or a guarantee of exam outcomes. This is the initial prototype; future work can add weekly time allocation, syllabus import, prerequisite dependencies, practice-question tracking and richer analytics.
