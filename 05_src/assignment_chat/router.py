from safety.guardrails import guardrails_check
from services.api_weather import get_weather_summary


def route_and_respond(message, history, state):
    state = state or {}

    # 1) Guardrails first
    gr = guardrails_check(message)
    if gr.blocked:
        state["last_block_reason"] = gr.reason
        return gr.response, state

    # 2) Routing (minimal for now: weather vs default)
    text = (message or "").lower()
    weather_keywords = ["weather", "forecast", "temperature", "rain", "snow", "wind", "humidity"]

    if any(k in text for k in weather_keywords):
        state["last_service"] = "weather_api"
        return get_weather_summary(message), state

    state["last_service"] = "default"
    return (
        "TA mode ✅\n"
        "Try:\n"
        "- 'Vancouver weather tomorrow'\n"
        "- 'weather in Halifax'\n\n"
        "Next steps: we'll add semantic search (ChromaDB) as Service 2.",
        state,
    )