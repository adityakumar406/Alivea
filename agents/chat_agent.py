import os
from dotenv import load_dotenv

# Try to import OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

load_dotenv(override=True)

def get_coach_response(user_message, context_data, chat_history=None):
    """
    Generate a response from the AI coach based on user message and health context.
    
    Args:
        user_message (str): The interactive message from the user.
        context_data (dict): Dictionary containing:
            - user_profile
            - recent_logs
            - current_stats (wellness score, etc.)
        chat_history (list): List of previous messages [{"role": "user", "content": "..."}, ...]
        
    Returns:
        str: The AI's response
    """
    if not OPENAI_AVAILABLE:
        return "I'm sorry, my brain (OpenAI library) is not installed. Please install 'openai' to talk to me!"

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        # Rule-based fallback for basic interactions
        msg = user_message.lower()
        recent = context_data.get("recent_logs", [])
        latest = recent[0] if recent else {}
        
        if "next" in msg or "do today" in msg:
            if latest.get("stress_level") == "high":
                return "Your stress levels have been high. I recommend a low-intensity recovery today, like a 20-minute walk or some light yoga. 🌿"
            elif latest.get("sleep_hours", 7) < 6:
                return "Since you're a bit short on sleep, focus on hydration and maybe a short power nap. Keep today's workout light. 💧"
            else:
                return "You're looking good! Stick to your planned workout and keep that momentum going! 🚀"
        
        if "sleep" in msg:
            avg_sleep = sum(l.get("sleep_hours", 0) for l in recent[:7]) / (len(recent[:7]) or 1)
            if avg_sleep < 7:
                return f"Your average sleep is about {avg_sleep:.1f}h. Aiming for 7-8h would really boost your recovery and cognitive performance! 🌙"
            else:
                return "Your sleep patterns look solid! Consistency is key to a healthy circadian rhythm."
        
        if "stress" in msg:
            return "Managing stress is vital. Try deep breathing exercises or a quick 5-minute meditation session to lower your cortisol. 🧘"

        if "hello" in msg or "hi" in msg:
            name = context_data.get("user_profile", {}).get("name", "Champion")
            return f"Hello {name}! I'm Alivea, your fitness coach. How can I help you progress toward your goals today? ✨"

        return "I'm ready to help! While my advanced interactive mode requires an OpenAI API Key in the .env file, I can still see your data. You've been doing well with your recent logs! What specific advice are you looking for?"

    # Construct system prompt with context
    user_profile = context_data.get("user_profile", {})
    recent_logs = context_data.get("recent_logs", [])
    
    # Summarize recent activity
    log_summary = "No recent logs."
    if recent_logs:
        log_summary = "Recent Activity:\n"
        for log in recent_logs[:5]: # Last 5 logs
            log_summary += f"- {log.get('date')}: Sleep {log.get('sleep_hours')}h, Stress {log.get('stress_level')}, Workout: {'Missed' if log.get('missed_workout') else 'Done'}\n"

    system_prompt = f"""You are Alivea, an empathetic, high-performance AI fitness and wellness coach.
Your goal is to provide real-time, actionable advice based on the user's data.

User Profile:
- Name: {user_profile.get('name', 'Champion')}
- Goal: {user_profile.get('goal', 'General Fitness')}
- Level: {user_profile.get('level', 1)}

User's Recent Context:
{log_summary}

Current Wellness Score: {context_data.get('wellness_score', 'N/A')}

Guidelines:
1. Be encouraging but firm when needed (e.g., if sleep is consistently low).
2. Keep responses concise (under 3-4 sentences unless asked for detail).
3. Use emojis moderately to be friendly.
4. Focus on the user's specific query. If they ask about future activities, analyze their recent trends (e.g., "Since you missed a workout yesterday...") and suggest specific actions.
5. If the user asks for a plan, provide a specific mini-plan for today/tomorrow.

"""

    messages = [{"role": "system", "content": system_prompt}]
    
    # Add history
    if chat_history:
        # Limit history to last 6 messages to save tokens/context
        messages.extend(chat_history[-6:])
    
    # Add current message
    messages.append({"role": "user", "content": user_message})

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini", # or gpt-3.5-turbo
            messages=messages,
            temperature=0.7,
            max_tokens=250
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"I encountered an error thinking about that: {str(e)}"

def generate_daily_insight(context_data):
    """
    Generate proactive daily insight/advice without user input.
    """
    if not OPENAI_AVAILABLE:
        return None

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    user_profile = context_data.get("user_profile", {})
    recent_logs = context_data.get("recent_logs", [])
    
    log_summary = "No recent logs."
    if recent_logs:
        log_summary = "Recent Activity:\n"
        for log in recent_logs[:7]: # Last 7 logs for broader context
            log_summary += f"- {log.get('date')}: Sleep {log.get('sleep_hours')}h, Stress {log.get('stress_level')}, Workout: {'Missed' if log.get('missed_workout') else 'Done'}\n"

    system_prompt = f"""You are Alivea, a proactive high-performance AI coach.
Analyze the user's recent data and generate a specific, actionable daily insight for today.

User: {user_profile.get('name', 'Champion')}
Goal: {user_profile.get('goal', 'Fitness')}

Data:
{log_summary}

Task:
1. Generate a friendly "Coach Message" (max 2 sentences) greeting the user and commenting on their trend.
2. Generate 3 specific "Suggestions" (short, actionable items like "Drink 3L water", "10min stretch").
3. Generate a "Prediction" based on their patterns.

Format your response as a JSON object with keys: "coach_msg", "suggestions" (list of strings), "prediction", "agent_thoughts".
"""

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": system_prompt}],
            temperature=0.7,
            response_format={"type": "json_object"},
            max_tokens=400
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error generating insight: {e}")
        return None
