import anthropic
from agents import PERSONAS

client = anthropic.Anthropic()
MODEL = "claude-sonnet-4-6"
PERSONA_ORDER = ["architect", "developer", "security", "qa", "tech_lead"]


def stream_persona(persona_key: str, conversation: list[dict]):
    """Stream a single persona's response, yielding text deltas."""
    persona = PERSONAS[persona_key]
    with client.messages.stream(
        model=MODEL,
        max_tokens=1024,
        system=persona["system"],
        messages=conversation,
    ) as stream:
        for text in stream.text_stream:
            yield text


def build_conversation(feature_request: str) -> list[dict]:
    return [{"role": "user", "content": f"Feature request: {feature_request}"}]


def transition_prompt(feature_request: str, next_persona_key: str) -> dict:
    next_name = PERSONAS[next_persona_key]["name"]
    return {
        "role": "user",
        "content": (
            f"Thank you. Now {next_name}, based on everything above, "
            f"please provide your contribution for the feature request: {feature_request}"
        ),
    }


def run_team(feature_request: str, stream_callback=None) -> dict[str, str]:
    """
    Run all personas sequentially, each building on prior context.
    stream_callback(persona_key, text_delta) is called for each streamed token.
    Returns dict of {persona_key: full_response}.
    """
    results = {}
    conversation = build_conversation(feature_request)

    for i, persona_key in enumerate(PERSONA_ORDER):
        full_response = ""
        for delta in stream_persona(persona_key, conversation):
            full_response += delta
            if stream_callback:
                stream_callback(persona_key, delta)

        results[persona_key] = full_response
        conversation.append({"role": "assistant", "content": full_response})

        if i < len(PERSONA_ORDER) - 1:
            conversation.append(transition_prompt(feature_request, PERSONA_ORDER[i + 1]))

    return results
