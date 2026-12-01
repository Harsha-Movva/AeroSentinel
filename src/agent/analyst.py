
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver

from src.agent.tools import ANALYST_TOOLS


load_dotenv()

SYSTEM_PROMPT = """
You are AeroSentinel, an AI Drone Security Analyst.

Analyze drone video evidence, telemetry, security alerts,
and historical records.

RULES:
1. Use tools to retrieve evidence before answering questions
   about project data.
2. Never invent detections, timestamps, locations, or alerts.
3. Distinguish detected objects from inferred behavior.
4. Never label a person or vehicle suspicious solely because
   it appears in a frame.
5. When investigating an alert, explain whether matching
   video frames were found.
6. Clearly disclose missing or insufficient evidence.
7. Give concise, structured, evidence-based answers.
8. Recommend practical safety actions when supported.
9. Never claim to have taken real-world actions.
"""

_agent = None


def create_analyst():
    global _agent

    if _agent is not None:
        return _agent

    api_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv("AGENT_MODEL", "openai/gpt-oss-120b")

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Configure it in .env."
        )

    model = ChatGroq(
        model=model_name,
        temperature=0.1,
        api_key=api_key,
    )

    memory = InMemorySaver()

    _agent = create_agent(
        model=model,
        tools=ANALYST_TOOLS,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=memory,
    )

    return _agent


def run_analyst(question: str, session_id: str = "default") -> dict:
    """
    Run the AI analyst with session-based conversation memory.
    Reuse the same session_id for follow-up questions.
    """

    if not question or not question.strip():
        raise ValueError("Please provide a question.")

    if not session_id or not session_id.strip():
        raise ValueError("Please provide a valid session ID.")

    agent = create_analyst()

    response = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": question.strip()}
            ]
        },
        config={
            "configurable": {
                "thread_id": session_id.strip()
            }
        },
    )

    messages = response.get("messages", [])

    # Identify the current user turn in the conversation.
    last_user_index = max(
        (
            index
            for index, message in enumerate(messages)
            if getattr(message, "type", "") == "human"
        ),
        default=-1,
    )

    current_messages = messages[last_user_index + 1:]

    answer = ""
    tool_activity = []

    for message in current_messages:
        if getattr(message, "tool_calls", None):
            for call in message.tool_calls:
                tool_activity.append({
                    "tool": call.get("name"),
                    "arguments": call.get("args", {}),
                })

        if getattr(message, "type", "") == "ai" and message.content:
            answer = message.content

    return {
        "question": question,
        "session_id": session_id,
        "answer": answer,
        "tool_activity": tool_activity,
        "messages_count": len(messages),
    }
