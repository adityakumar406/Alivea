import sys, os
sys.path.append('c:/Users/Rexxon/Desktop/care_fit_agent')
from agents.recommendation_agent import generate_ai_recommendation

# Sample user state
user_state = {
    "stress": "high",
    "sleep_hours": 5.5,
    "energy": "low",
    "missed_days": 4,
}
# Sample recent logs (last 7 days)
recent_logs = [
    {"date": "2026-01-10", "sleep_hours": 6, "missed_workout": False, "stress_level": "medium", "energy_level": "medium"},
    {"date": "2026-01-11", "sleep_hours": 5, "missed_workout": True, "stress_level": "high", "energy_level": "low"},
    {"date": "2026-01-12", "sleep_hours": 7, "missed_workout": False, "stress_level": "low", "energy_level": "high"},
    {"date": "2026-01-13", "sleep_hours": 5.5, "missed_workout": True, "stress_level": "high", "energy_level": "low"},
    {"date": "2026-01-14", "sleep_hours": 6, "missed_workout": False, "stress_level": "medium", "energy_level": "medium"},
    {"date": "2026-01-15", "sleep_hours": 5, "missed_workout": True, "stress_level": "high", "energy_level": "low"},
    {"date": "2026-01-16", "sleep_hours": 5.5, "missed_workout": False, "stress_level": "high", "energy_level": "low"},
]
# Sample user profile
user_profile = {
    "name": "Alex",
    "age": 30,
    "activity_level": "moderate",
    "goal": "lose weight",
}
rec = generate_ai_recommendation(user_state, recent_logs, user_profile)
print(rec)
