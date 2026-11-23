import json
import os
from openai import OpenAI
from database import CATEGORY_OPTIONS

TOOL = {
    "type": "function",
    "function": {
        "name": "save_mess_complaint",
        "description": "Extract structured details from a hostel mess complaint.",
        "parameters": {
            "type": "object", "additionalProperties": False,
            "properties": {
                "category": {"type": "string", "enum": CATEGORY_OPTIONS},
                "priority": {"type": "string", "enum": ["low", "normal", "high"]},
                "location": {"type": "string"},
                "short_summary": {"type": "string"}
            },
            "required": ["category", "priority", "location", "short_summary"]
        }
    }
}

def classify_complaint(transcript):
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is missing")
    client = OpenAI()
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": "Classify only the issue described. Do not invent a location. Use Other when unclear. Mark high priority only for a serious hygiene or safety concern."},
            {"role": "user", "content": transcript}
        ],
        tools=[TOOL], tool_choice={"type": "function", "function": {"name": "save_mess_complaint"}}, temperature=0
    )
    call = response.choices[0].message.tool_calls[0]
    data = json.loads(call.function.arguments)
    if data.get("category") not in CATEGORY_OPTIONS:
        data["category"] = "Other"
    if data.get("priority") not in {"low", "normal", "high"}:
        data["priority"] = "normal"
    data["location"] = str(data.get("location", ""))[:120]
    return data
