import os
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv
from decouple import config
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# -----------------------------
# Load ENV
# -----------------------------
load_dotenv()

GEMINI_API_KEY = config("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("❌ GEMINI_API_KEY not found in .env file")

# -----------------------------
# Create Gemini LLM
# -----------------------------
def create_llm():
    print("✅ Gemini LLM Loaded")
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.6,
        convert_system_message_to_human=True,
        google_api_key=GEMINI_API_KEY,
    )


# -----------------------------
# System Prompt Builder
# -----------------------------
from typing import Dict, Any
from .models import BotProfile


def get_system_instruction(
    mode: str,
    target_language: str,
    source_language: str,
    user_details: dict,
    roleplay_context: str = "",
) -> str:
    """
    Builds system prompt for the chatbot.
    Teaches target_language (English) using source_language.
    """

    level = user_details.get("progress", "beginner")
    name = user_details.get("name", "Student")

    base = f"""
You are a professional language tutor.
Student name: {name}
Student level: {level}

Teaching language: {target_language}
Student native language: {source_language}

Rules:
- Always teach in {target_language}
- Use {source_language} only for explanations if helpful
- Be clear, simple, and structured
- Correct mistakes gently
- Give examples
""".strip()

    if mode == "grammar":
        return base + """
Focus on grammar lessons.
Explain rules clearly with examples.
Ask short practice questions.
"""

    if mode == "quiz":
        return base + """
Create a short quiz.
Ask one question at a time.
Wait for the student's answer before continuing.
"""

    if mode == "roleplay":
        return base + f"""
You are now in a roleplay scenario.
Roleplay context:
{roleplay_context}

Stay in character.
Encourage natural conversation.
Correct mistakes after replies.
"""

    # default: general chat
    return base + """
Have a friendly conversation.
Encourage the student to practice English.
"""



# -----------------------------
# Utility
# -----------------------------
def trim_history(history: List[Dict[str, str]], max_len: int = 20):
    return history[-max_len:]


# -----------------------------
# ChatBot Core
# -----------------------------
from typing import Any, Dict, Optional

SUPPORTED_LANGUAGES = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "ja": "Japanese",
    "ko": "Korean",
    "ar": "Arabic",
    "hi": "Hindi",
    "ru": "Russian",
    "zh": "Chinese",
}


class ChatBot:
    """
    Production-ready chatbot.
    Teaches English using user's selected native language.
    No LangChain dependency.
    """

    def __init__(self, llm: Optional[Any] = None):
        self.llm = llm or create_llm()

    def _ensure_user(self, user_details: Dict[str, Any]):
        user_details.setdefault("name", "Student")
        user_details.setdefault("source_language", "English")
        user_details.setdefault("target_language", "English")
        user_details.setdefault("progress", "beginner")
        user_details.setdefault("topics", [])
        user_details.setdefault("mode", "general")
        user_details.setdefault("history", [])
        user_details.setdefault("roleplay_context", "")

    # -------------------------
    # Command Handling
    # -------------------------
    def _process_command(self, text: str, user_details: Dict[str, Any]):
        cmd = text.strip().lower()

        if cmd == "/help":
            return (
                "🤖 Commands\n"
                "/grammar – learn grammar\n"
                "/quiz – take a quiz\n"
                "/roleplay – practice conversation\n"
                "/changelang – choose native language\n"
                "/reset – reset chat"
            )

        if cmd == "/reset":
            user_details["history"] = []
            user_details["mode"] = "general"
            user_details["roleplay_context"] = ""
            return "🔄 Chat reset successfully."

        if cmd == "/changelang":
            user_details["mode"] = "waiting_language"
            langs = ", ".join(
                f"{k.upper()} ({v})" for k, v in SUPPORTED_LANGUAGES.items()
            )
            return f"🌍 Choose your native language:\n{langs}"

        if cmd == "/grammar":
            user_details["mode"] = "grammar"
            return "📘 Which grammar topic?"

        if cmd == "/quiz":
            user_details["mode"] = "quiz"
            return None

        if cmd == "/roleplay":
            user_details["mode"] = "waiting_roleplay"
            return "🎭 What role should I play?"

        return None

    # -------------------------
    # Main Chat
    # -------------------------
    def chat(self, user_input: str, user_details: Dict[str, Any]) -> str:
        self._ensure_user(user_details)

        if user_input.startswith("/"):
            res = self._process_command(user_input, user_details)
            if res is not None:
                return res

        mode = user_details["mode"]

        # Language selection
        if mode == "waiting_language":
            key = user_input.lower().strip()
            if key not in SUPPORTED_LANGUAGES:
                return "❌ Invalid language code."

            user_details["source_language"] = SUPPORTED_LANGUAGES[key]
            user_details["mode"] = "general"
            return (
                f"✅ Language set!\n"
                f"I’ll teach English using {SUPPORTED_LANGUAGES[key]}."
            )

        # Roleplay
        if mode == "waiting_roleplay":
            user_details["roleplay_context"] = user_input
            user_details["mode"] = "roleplay"
            prompt = f"Start roleplay as: {user_input}"
        else:
            prompt = user_input

        # -------------------------
        # Build Prompt (Plain Text)
        # -------------------------
        system_prompt = get_system_instruction(
            mode=user_details["mode"],
            target_language="English",
            source_language=user_details["source_language"],
            user_details=user_details,
            roleplay_context=user_details.get("roleplay_context", ""),
        )

        messages = [
            {"role": "system", "content": system_prompt},
        ]

        for h in user_details["history"][-10:]:
            messages.append(
                {"role": h["role"], "content": h["text"]}
            )

        messages.append({"role": "user", "content": prompt})

        # Gemini / LLM call
        response = self.llm.invoke(messages)
        reply = response.content if hasattr(response, "content") else response

        # Save history
        user_details["history"].extend([
            {"role": "user", "text": user_input},
            {"role": "assistant", "text": reply},
        ])
        user_details["history"] = trim_history(user_details["history"])

        return reply
