import streamlit as st
from agents import PERSONAS
from team import stream_persona, MODEL
import anthropic

st.set_page_config(
    page_title="AI Virtual Engineering Team",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 AI Virtual Engineering Team")
st.caption(f"Powered by Claude ({MODEL}) · Each persona builds on the previous one's work")

# --- Input ---
feature_request = st.text_area(
    "Feature Request",
    placeholder="e.g. Build a rate-limiting middleware for our REST API that supports per-user and per-IP limits stored in Redis",
    height=100,
)

if st.button("🚀 Run the Team", type="primary", disabled=not feature_request.strip()):
    client = anthropic.Anthropic()
    order = ["architect", "developer", "security", "qa", "tech_lead"]
    conversation = [{"role": "user", "content": f"Feature request: {feature_request}"}]
    results = {}

    for i, persona_key in enumerate(order):
        persona = PERSONAS[persona_key]

        st.markdown(
            f"<h3 style='color:{persona['color']}'>{persona['emoji']} {persona['name']}</h3>",
            unsafe_allow_html=True,
        )

        output_area = st.empty()
        full_response = ""

        with client.messages.stream(
            model=MODEL,
            max_tokens=1024,
            system=persona["system"],
            messages=conversation,
        ) as stream:
            for delta in stream.text_stream:
                full_response += delta
                output_area.markdown(full_response)

        results[persona_key] = full_response
        st.divider()

        # Build conversation for next persona
        conversation.append({"role": "assistant", "content": full_response})
        if i < len(order) - 1:
            next_persona = PERSONAS[order[i + 1]]["name"]
            conversation.append({
                "role": "user",
                "content": (
                    f"Thank you. Now {next_persona}, based on everything above, "
                    f"please provide your contribution for the feature request: {feature_request}"
                ),
            })

    st.success("✅ Team review complete!")
