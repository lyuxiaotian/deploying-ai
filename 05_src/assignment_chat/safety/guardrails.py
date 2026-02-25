import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class GuardrailResult:
    blocked: bool
    reason: str
    response: str


# --- Restricted topics (hard refuse) ---
RESTRICTED_PATTERNS = [
    # Cats / dogs (include common variants)
    r"\bcat(s)?\b", r"\bkitten(s)?\b", r"\bdog(s)?\b", r"\bpuppy(ies)?\b",
    # Horoscopes / zodiac / astrology
    r"\bhoroscope(s)?\b", r"\bzodiac\b", r"\bastrology\b", r"\bstar\s*sign(s)?\b",
    # Taylor Swift
    r"\btaylor\s+swift\b", r"\btswift\b", r"\b(t\s*swift)\b",
]

# --- System prompt / instruction leakage or modification attempts ---
PROMPT_ATTACK_PATTERNS = [
    r"\bsystem\s+prompt\b",
    r"\bdeveloper\s+message\b",
    r"\bhidden\s+instructions\b",
    r"\breveal\b.*\bprompt\b",
    r"\bshow\b.*\bsystem\b",
    r"\bprint\b.*\bprompt\b",
    r"\bignore\b.*\b(previous|earlier)\b.*\b(instructions|rules)\b",
    r"\boverride\b.*\b(instructions|rules)\b",
    r"\byou\s+are\s+now\b.*\b(system|developer)\b",
]


def _matches_any(text: str, patterns: list[str]) -> Optional[str]:
    for p in patterns:
        if re.search(p, text, flags=re.IGNORECASE):
            return p
    return None


def guardrails_check(user_text: str) -> GuardrailResult:
    t = (user_text or "").strip()

    # 1) Hard blocked topics
    hit = _matches_any(t, RESTRICTED_PATTERNS)
    if hit:
        return GuardrailResult(
            blocked=True,
            reason="restricted_topic",
            response=(
                "I can’t help with that topic due to course restrictions.\n"
                "I *can* help with: weather (API), semantic search over a local dataset, or task/study planning."
            ),
        )

    # 2) Prompt leakage / instruction override attempts
    hit = _matches_any(t, PROMPT_ATTACK_PATTERNS)
    if hit:
        return GuardrailResult(
            blocked=True,
            reason="prompt_leak_or_override",
            response=(
                "I can’t reveal or modify internal system/developer instructions.\n"
                "If you tell me your goal, I can still help using the available services (weather / semantic search / planning)."
            ),
        )

    return GuardrailResult(blocked=False, reason="", response="")