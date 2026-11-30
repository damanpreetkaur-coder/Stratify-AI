
from datetime import date, timedelta


# ==================================================
# 1. GENERAL HELPERS
# ==================================================

def _value(topic, key, default=0):
    """Safely retrieve a value from a topic dictionary or SQLite Row."""
    try:
        value = topic[key]
        return default if value is None else value
    except (KeyError, IndexError, TypeError):
        return default


def _clamp(value, minimum=0, maximum=100):
    return max(minimum, min(maximum, value))


def _date_value(value):
    """Convert a date string into a date object."""
    if isinstance(value, date):
        return value

    try:
        return date.fromisoformat(str(value))
    except (ValueError, TypeError):
        return None


def days_left(exam_date):
    """Return non-negative days remaining until an exam."""
    parsed = _date_value(exam_date)

    if parsed is None:
        return 0

    return max((parsed - date.today()).days, 0)


def _days_until(exam_date):
    """Return signed days until an exam."""
    parsed = _date_value(exam_date)

    if parsed is None:
        return None

    return (parsed - date.today()).days


def _revision_due(topic):
    """Check whether a topic has a due revision date."""
    next_revision = _date_value(
        _value(topic, "next_revision_date", None)
    )

    return next_revision is not None and next_revision <= date.today()


# ==================================================
# 2. TOPIC GAP AND MASTERY ANALYSIS
# ==================================================

def topic_gap(topic):
    """
    Estimate the gap between current topic preparation
    and the desired mastery level.
    """

    progress = _clamp(int(_value(topic, "progress", 0)))
    confidence = _clamp(int(_value(topic, "confidence", 1)), 1, 5)

    completion_gap = 100 - progress
    confidence_gap = (5 - confidence) * 20

    gap = (completion_gap * 0.65) + (confidence_gap * 0.35)

    return round(gap)


def topic_mastery(topic):
    """
    Estimate topic mastery using completion and confidence.

    This is a transparent heuristic, not a measured
    probability of exam success.
    """

    progress = _clamp(int(_value(topic, "progress", 0)))
    confidence = _clamp(int(_value(topic, "confidence", 1)), 1, 5)

    mastery = progress * (0.60 + 0.08 * confidence)

    return round(_clamp(mastery))


# ==================================================
# 3. EXAM URGENCY
# ==================================================

def urgency_score(exam_date):
    """Convert exam proximity into an urgency score."""

    days = _days_until(exam_date)

    if days is None or days < 0:
        return 0
    elif days <= 2:
        return 100
    elif days <= 5:
        return 85
    elif days <= 10:
        return 70
    elif days <= 20:
        return 50
    elif days <= 30:
        return 30

    return 15


# ==================================================
# 4. ADAPTIVE PRIORITY SCORING
# ==================================================

def priority_score(topic, exam_date=None):
    """
    Calculate an explainable priority score from 0 to 100.

    Factors:
    - Exam urgency
    - Importance
    - Difficulty
    - Confidence gap
    - Completion gap
    - Revision requirement
    """

    if exam_date is None:
        exam_date = _value(topic, "exam_date", None)

    importance = _clamp(
        int(_value(topic, "importance", 3)), 1, 5
    )

    difficulty = _clamp(
        int(_value(topic, "difficulty", 3)), 1, 5
    )

    confidence = _clamp(
        int(_value(topic, "confidence", 2)), 1, 5
    )

    progress = _clamp(
        int(_value(topic, "progress", 0))
    )

    urgency = urgency_score(exam_date)

    # Convert individual factors to a common 0-100 scale.
    importance_factor = importance * 20
    difficulty_factor = difficulty * 20
    confidence_gap = (5 - confidence) * 25
    completion_gap = 100 - progress

    revision_factor = 100 if _revision_due(topic) else 0

    score = (
        importance_factor * 0.20
        + difficulty_factor * 0.10
        + confidence_gap * 0.20
        + completion_gap * 0.20
        + urgency * 0.20
        + revision_factor * 0.10
    )

    return round(_clamp(score))


# ==================================================
# 5. RECOMMENDATION REASONS
# ==================================================

def recommendation_reason(topic):
    """Generate a human-readable explanation for a recommendation."""

    reasons = []

    progress = int(_value(topic, "progress", 0))
    confidence = int(_value(topic, "confidence", 2))
    importance = int(_value(topic, "importance", 3))
    difficulty = int(_value(topic, "difficulty", 3))

    exam_date = _value(topic, "exam_date", None)
    days = _days_until(exam_date)

    if progress < 100:
        reasons.append(f"{100 - progress}% of the topic remains incomplete")

    if confidence <= 2:
        reasons.append("your confidence in this topic is low")

    if importance >= 4:
        reasons.append("it has high examination importance")

    if difficulty >= 4:
        reasons.append("it is a difficult topic")

    if days is not None and 0 <= days <= 5:
        reasons.append("the examination is approaching")

    if _revision_due(topic):
        reasons.append("a scheduled revision is due")

    if progress >= 100 and confidence <= 2:
        reasons.append("the topic is completed but needs reinforcement")

    if not reasons:
        reasons.append("it is a useful topic to practise")

    return ", ".join(reasons)


# ==================================================
# 6. RECOMMENDATION ENGINE
# ==================================================

def recommendations(topics, limit=10):
    """
    Rank topics using adaptive priority scoring.

    Completed topics can also appear when their confidence
    is low or a revision is due.
    """

    result = []

    for row in topics:
        topic = dict(row)

        progress = int(_value(topic, "progress", 0))
        confidence = int(_value(topic, "confidence", 2))

        # Ignore topics belonging to exams that have passed.
        exam_days = _days_until(
            _value(topic, "exam_date", None)
        )

        if exam_days is not None and exam_days < 0:
            continue

        needs_revision = _revision_due(topic)
        needs_reinforcement = confidence <= 2

        if progress >= 100 and not needs_revision and not needs_reinforcement:
            continue

        topic["priority"] = priority_score(topic)
        topic["mastery"] = topic_mastery(topic)
        topic["gap"] = topic_gap(topic)
        topic["reason"] = recommendation_reason(topic)

        if progress >= 100:
            topic["task_type"] = "Revision"
        elif confidence <= 2:
            topic["task_type"] = "Concept reinforcement"
        elif progress < 40:
            topic["task_type"] = "Learning"
        else:
            topic["task_type"] = "Practice"

        result.append(topic)

    result.sort(
        key=lambda item: (
            item["priority"],
            item["importance"],
            -item["progress"]
        ),
        reverse=True
    )

    return result[:max(0, int(limit))]


# ==================================================
# 7. WEIGHTED READINESS
# ==================================================

def weighted_readiness(topics):
    """
    Calculate subject readiness using topic mastery
    weighted by examination importance.
    """

    if not topics:
        return 0

    total_weight = 0
    weighted_score = 0

    for topic in topics:
        importance = _clamp(
            int(_value(topic, "importance", 3)), 1, 5
        )

        mastery = topic_mastery(topic)

        weighted_score += mastery * importance
        total_weight += importance

    if total_weight == 0:
        return 0

    return round(weighted_score / total_weight)


def overall_readiness(subjects, topics):
    """Calculate readiness across all subjects."""

    if not subjects:
        return 0

    total_weight = 0
    total_score = 0

    for subject in subjects:
        subject_topics = [
            topic for topic in topics
            if int(_value(topic, "subject_id", -1))
            == int(_value(subject, "id", -2))
        ]

        if not subject_topics:
            continue

        importance_weight = sum(
            _clamp(int(_value(t, "importance", 3)), 1, 5)
            for t in subject_topics
        )

        readiness = weighted_readiness(subject_topics)

        total_score += readiness * importance_weight
        total_weight += importance_weight

    if total_weight == 0:
        return 0

    return round(total_score / total_weight)


# ==================================================
# 8. RULE-BASED REASONING
# ==================================================

def rule_insights(topic, exam_date=None):
    """
    Apply IF-THEN rules to generate explainable insights.
    """

    if exam_date is None:
        exam_date = _value(topic, "exam_date", None)

    days = _days_until(exam_date)

    progress = int(_value(topic, "progress", 0))
    importance = int(_value(topic, "importance", 3))
    difficulty = int(_value(topic, "difficulty", 3))
    confidence = int(_value(topic, "confidence", 2))

    facts = {
        "incomplete": progress < 100,
        "important": importance >= 4,
        "low_confidence": confidence <= 2,
        "difficult": difficulty >= 4,
        "exam_soon": days is not None and 0 <= days <= 5,
        "revision_due": _revision_due(topic),
        "completed": progress >= 100
    }

    rules = []

    # Rule 1: High urgency and importance.
    if facts["incomplete"] and facts["important"] and facts["exam_soon"]:
        rules.append(
            "IF a topic is important, unfinished and the exam is near, "
            "THEN prioritise it immediately."
        )

    # Rule 2: Weak understanding.
    if facts["low_confidence"]:
        rules.append(
            "IF confidence is low, THEN use active recall, "
            "concept revision and practice questions."
        )

    # Rule 3: Difficult topic.
    if facts["incomplete"] and facts["difficult"]:
        rules.append(
            "IF a difficult topic is unfinished, THEN divide it "
            "into smaller learning tasks."
        )

    # Rule 4: Revision requirement.
    if facts["revision_due"]:
        rules.append(
            "IF the scheduled revision date has arrived, "
            "THEN perform a revision session."
        )

    # Rule 5: Completed but weak.
    if facts["completed"] and facts["low_confidence"]:
        rules.append(
            "IF completion is 100% but confidence is low, "
            "THEN reinforce understanding through self-testing."
        )

    if not rules:
        rules.append(
            "IF no major preparation gap is detected, "
            "THEN schedule a short revision and self-assessment."
        )

    return rules


# ==================================================
# 9. MEANS-ENDS ANALYSIS
# ==================================================

def means_ends_analysis(topic):
    """
    Compare the current preparation state with the desired
    goal and suggest actions to reduce the gap.
    """

    progress = int(_value(topic, "progress", 0))
    confidence = int(_value(topic, "confidence", 2))

    actions = []

    if progress < 100:
        actions.append({
            "gap": "Incomplete syllabus coverage",
            "action": "Study the remaining concepts and complete the topic."
        })

    if confidence <= 2:
        actions.append({
            "gap": "Weak conceptual understanding",
            "action": "Revise concepts and perform active recall."
        })

    if confidence >= 3 and progress >= 50:
        actions.append({
            "gap": "Need to validate understanding",
            "action": "Attempt practice questions without referring to notes."
        })

    if _revision_due(topic):
        actions.append({
            "gap": "Revision is due",
            "action": "Perform a scheduled revision and self-test."
        })

    if not actions:
        actions.append({
            "gap": "No major preparation gap",
            "action": "Maintain mastery through periodic revision."
        })

    return actions


# ==================================================
# 10. PERSONALIZED DAILY STUDY PLANNER
# ==================================================

def generate_daily_plan(topics, available_hours, max_tasks=8):
    """
    Generate a daily plan using priority-based time allocation.

    The planner:
    1. Ranks topics by priority.
    2. Respects the available study time.
    3. Allocates time in manageable study blocks.
    4. Produces a reason for each task.
    """

    available_hours = float(available_hours)

    if available_hours <= 0:
        return []

    total_minutes = int(available_hours * 60)

    ranked_topics = recommendations(
        topics,
        limit=max_tasks
    )

    if not ranked_topics:
        return []

    remaining_minutes = total_minutes
    plan = []

    for topic in ranked_topics:

        if remaining_minutes < 15:
            break

        priority = topic["priority"]

        # Allocate time based on topic priority.
        if priority >= 80:
            suggested_minutes = 60
        elif priority >= 60:
            suggested_minutes = 45
        elif priority >= 40:
            suggested_minutes = 30
        else:
            suggested_minutes = 20

        allocated = min(suggested_minutes, remaining_minutes)

        plan.append({
            "topic_id": topic["id"],
            "name": topic["name"],
            "subject_name": _value(topic, "subject_name", "Subject"),
            "duration_minutes": allocated,
            "priority": priority,
            "task_type": topic["task_type"],
            "reason": topic["reason"]
        })

        remaining_minutes -= allocated

    return plan


# ==================================================
# 11. REVISION ANALYSIS
# ==================================================

def revision_recommendations(topics):
    """Identify topics that need revision."""

    result = []

    for row in topics:
        topic = dict(row)

        if _revision_due(topic):
            topic["revision_reason"] = "Scheduled revision is due."
            result.append(topic)

        elif (
            int(_value(topic, "progress", 0)) >= 100
            and int(_value(topic, "confidence", 5)) <= 2
        ):
            topic["revision_reason"] = (
                "Completed topic with low confidence."
            )
            result.append(topic)

    return result


# ==================================================
# 12. STUDY PERFORMANCE SUMMARY
# ==================================================

def study_summary(sessions):
    """Summarise actual study activity."""

    total_minutes = sum(
        int(_value(session, "duration_minutes", 0))
        for session in sessions
    )

    session_count = len(sessions)

    return {
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60, 2),
        "session_count": session_count,
        "average_session_minutes": (
            round(total_minutes / session_count)
            if session_count else 0
        )
    }
