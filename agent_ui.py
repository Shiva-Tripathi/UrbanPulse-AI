import streamlit as st
import os
import requests
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain.tools import tool as lc_tool
from langchain_core.messages import ToolMessage, HumanMessage

load_dotenv()

st.set_page_config(
    page_title="UrbanPulse AI",
    page_icon="🏙️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700;800&family=DM+Mono:ital,wght@0,300;0,400;0,500;1,300&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background: #0a0a0f !important;
    color: #e8e4dc;
    font-family: 'Syne', sans-serif;
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse 60% 40% at 20% 10%, rgba(255,180,0,0.07) 0%, transparent 60%),
        radial-gradient(ellipse 50% 50% at 80% 90%, rgba(0,200,180,0.06) 0%, transparent 60%),
        #0a0a0f !important;
}

[data-testid="stHeader"] { background: transparent !important; }
.block-container { padding: 2.5rem 1.5rem 4rem !important; max-width: 760px !important; }

.hero { text-align: center; padding: 3rem 0 2rem; }
.hero-eyebrow {
    font-family: 'DM Mono', monospace; font-size: 0.7rem;
    letter-spacing: 0.25em; text-transform: uppercase;
    color: #f5b800; opacity: 0.8; margin-bottom: 1rem;
}
.hero-title {
    font-size: clamp(2.8rem, 8vw, 5rem); font-weight: 800;
    line-height: 0.95; letter-spacing: -0.03em;
    background: linear-gradient(135deg, #f5f0e8 30%, #f5b800 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.hero-sub {
    font-family: 'DM Mono', monospace; font-size: 0.8rem;
    color: #6b6758; margin-top: 1rem; letter-spacing: 0.05em;
}

.chip-row { display: flex; gap: 0.5rem; justify-content: center; margin: 1.5rem 0 2.5rem; flex-wrap: wrap; }
.chip { font-family: 'DM Mono', monospace; font-size: 0.65rem; letter-spacing: 0.12em; text-transform: uppercase; padding: 0.3rem 0.8rem; border-radius: 999px; border: 1px solid; }
.chip-weather { border-color: #f5b800; color: #f5b800; background: rgba(245,184,0,0.07); }
.chip-news    { border-color: #00c8b4; color: #00c8b4; background: rgba(0,200,180,0.07); }
.chip-ai      { border-color: #a78bfa; color: #a78bfa; background: rgba(167,139,250,0.07); }

[data-testid="stTextInput"] input {
    background: rgba(255,255,255,0.04) !important; border: 1px solid rgba(245,184,0,0.25) !important;
    border-radius: 12px !important; color: #e8e4dc !important;
    font-family: 'Syne', sans-serif !important; font-size: 1rem !important;
    padding: 0.85rem 1.2rem !important; caret-color: #f5b800; transition: border-color 0.2s ease;
}
[data-testid="stTextInput"] input:focus {
    border-color: rgba(245,184,0,0.7) !important;
    box-shadow: 0 0 0 3px rgba(245,184,0,0.08) !important;
}
[data-testid="stTextInput"] input::placeholder { color: #4a4740 !important; }

.stButton > button {
    width: 100%; background: linear-gradient(135deg, #f5b800, #e8a000) !important;
    color: #0a0a0f !important; font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important; font-size: 0.85rem !important;
    letter-spacing: 0.08em !important; text-transform: uppercase !important;
    border: none !important; border-radius: 12px !important;
    padding: 0.75rem 1.5rem !important; cursor: pointer !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}
.stButton > button:hover { transform: translateY(-1px) !important; box-shadow: 0 6px 24px rgba(245,184,0,0.3) !important; }
.stButton > button:active { transform: translateY(0) !important; }

.approval-box {
    background: rgba(245,184,0,0.06); border: 1px solid rgba(245,184,0,0.3);
    border-left: 3px solid #f5b800; border-radius: 12px; padding: 1.2rem 1.4rem; margin: 1.5rem 0;
}
.approval-box .approval-label {
    font-family: 'DM Mono', monospace; font-size: 0.65rem;
    letter-spacing: 0.18em; text-transform: uppercase; color: #f5b800; margin-bottom: 0.5rem;
}
.approval-box .approval-tool { font-size: 1.1rem; font-weight: 700; color: #f0ece4; }
.approval-box .approval-arg { font-family: 'DM Mono', monospace; font-size: 0.8rem; color: #8a8570; margin-top: 0.25rem; }

.result-card {
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
    border-radius: 16px; padding: 1.6rem 1.8rem; margin: 1rem 0;
    position: relative; overflow: hidden;
}
.result-card::before {
    content: ''; position: absolute; inset: 0; border-radius: 16px;
    background: linear-gradient(135deg, rgba(245,184,0,0.04) 0%, transparent 60%); pointer-events: none;
}
.result-card .card-tag {
    font-family: 'DM Mono', monospace; font-size: 0.6rem;
    letter-spacing: 0.2em; text-transform: uppercase; color: #4a4740; margin-bottom: 0.75rem;
}
.result-card .card-body { font-size: 0.95rem; line-height: 1.7; color: #d4cfc6; white-space: pre-wrap; word-break: break-word; }

.card-weather .card-tag { color: #c49000; }
.card-weather { border-color: rgba(245,184,0,0.15); }
.card-news .card-tag { color: #00a896; }
.card-news { border-color: rgba(0,200,180,0.12); }
.card-answer .card-tag { color: #8b7cf8; }
.card-answer { border-color: rgba(167,139,250,0.15); }

.fancy-divider { text-align: center; margin: 2rem 0; position: relative; }
.fancy-divider::before {
    content: ''; position: absolute; top: 50%; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent);
}
.fancy-divider span {
    position: relative; background: #0a0a0f; padding: 0 1rem;
    font-family: 'DM Mono', monospace; font-size: 0.6rem;
    letter-spacing: 0.2em; text-transform: uppercase; color: #3a3830;
}

[data-testid="stSpinner"] p {
    font-family: 'DM Mono', monospace !important; font-size: 0.75rem !important;
    color: #6b6758 !important; letter-spacing: 0.1em !important;
}

.hist-item {
    display: flex; align-items: flex-start; gap: 0.75rem; padding: 0.9rem 1rem;
    border-radius: 10px; border: 1px solid rgba(255,255,255,0.05);
    background: rgba(255,255,255,0.02); margin-bottom: 0.5rem;
}
.hist-q { font-family: 'DM Mono', monospace; font-size: 0.7rem; color: #f5b800; flex-shrink: 0; padding-top: 0.1rem; }
.hist-text { font-size: 0.85rem; color: #8a8570; line-height: 1.5; }

#MainMenu, footer, [data-testid="stToolbar"] { display: none !important; }
</style>
""", unsafe_allow_html=True)


# ── Session state ──────────────────────────────────────────────────────────────
for k, v in {
    "history": [], "pending_tool": None, "messages": [],
    "weather_result": None, "news_result": None,
    "final_answer": None, "last_query": ""
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ── Tools ──────────────────────────────────────────────────────────────────────
def get_weather(city: str) -> str:
    api_key = os.getenv("OPENWEATHER_API_KEY")
    try:
        data = requests.get(
            f"http://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={api_key}&units=metric"
        ).json()
        if str(data.get("cod")) != "200":
            return f"Error: {data.get('message', 'Could not fetch weather')}"
        m = data["main"]
        return (f"🌡️  {m['temp']}°C (feels like {m['feels_like']}°C)\n"
                f"☁️  {data['weather'][0]['description'].title()}\n"
                f"💧 Humidity: {m['humidity']}%")
    except Exception as e:
        return f"Weather connection error: {e}"

def get_news(city: str) -> str:
    try:
        from tavily import TavilyClient
        results = TavilyClient(api_key=os.getenv("TAVILY_API_KEY")).search(
            query=f"latest news in {city}", search_depth="basic", max_results=5
        ).get("results", [])
        if not results:
            return f"No news found for {city}."
        return "\n\n".join(
            f"📰 {r.get('title', 'No title')}\n   🔗 {r.get('url', '')}\n   {r.get('content', '')[:120]}…"
            for r in results
        )
    except Exception as e:
        return f"News error: {e}"


# ── Agent ──────────────────────────────────────────────────────────────────────
def _make_llm():
    @lc_tool
    def weather_tool(city: str) -> str:
        """Get the current weather of a city in India."""
        return get_weather(city)

    @lc_tool
    def news_tool(city: str) -> str:
        """Get the latest news about a city."""
        return get_news(city)

    return ChatMistralAI(model="mistral-small-latest").bind_tools([weather_tool, news_tool])


def run_agent_step(denied: bool = False):
    """
    Call LLM with current messages. Never appends AIMessage if
    all tool_calls in last AIMessage are already answered — this
    prevents duplicates on Streamlit reruns.
    """
    from langchain_core.messages import AIMessage

    if denied and st.session_state.pending_tool:
        already = {m.tool_call_id for m in st.session_state.messages if isinstance(m, ToolMessage)}
        for tc in st.session_state.pending_tool["all_calls"]:
            if tc["id"] not in already:
                st.session_state.messages.append(
                    ToolMessage(content="Access denied by user.", tool_call_id=tc["id"])
                )
        st.session_state.pending_tool = None

    # Guard: if last AIMessage already has all its tool_calls answered, skip invoke
    for m in reversed(st.session_state.messages):
        if isinstance(m, AIMessage) and getattr(m, "tool_calls", None):
            answered = {msg.tool_call_id for msg in st.session_state.messages if isinstance(msg, ToolMessage)}
            pending_ids = {tc["id"] for tc in m.tool_calls}
            if pending_ids.issubset(answered):
                # All answered but no final response yet — this is a rerun, skip
                return
            break

    llm = _make_llm()
    ai  = llm.invoke(st.session_state.messages)

    if not ai.tool_calls:
        # Final answer — do NOT append to messages, just store it
        st.session_state.final_answer = ai.content
        st.session_state.pending_tool = None
        return

    # Has tool calls — append and queue first one for approval
    st.session_state.messages.append(ai)
    tc = ai.tool_calls[0]
    st.session_state.pending_tool = {
        "tool_name":    tc["name"],
        "tool_arg":     tc["args"].get("city", ""),
        "tool_call_id": tc["id"],
        "all_calls":    ai.tool_calls,
        "results":      {},
    }


def approve_tool():
    from langchain_core.messages import AIMessage

    info      = st.session_state.pending_tool
    tname     = info["tool_name"]
    city      = info["tool_arg"]
    tc_id     = info["tool_call_id"]
    all_calls = info["all_calls"]
    results   = info.get("results", {})

    result = get_weather(city) if tname == "weather_tool" else get_news(city)

    if tname == "weather_tool":
        st.session_state.weather_result = result
    else:
        st.session_state.news_result = result

    results[tc_id] = result
    current_index = next(i for i, c in enumerate(all_calls) if c["id"] == tc_id)

    if current_index < len(all_calls) - 1:
        # More tools pending — save results and show next
        next_tc = all_calls[current_index + 1]
        st.session_state.pending_tool = {
            "tool_name":    next_tc["name"],
            "tool_arg":     next_tc["args"].get("city", ""),
            "tool_call_id": next_tc["id"],
            "all_calls":    all_calls,
            "results":      results,
        }
    else:
        # All tools done — rebuild messages with correct order, then call LLM
        # Correct order: system, user, assistant(tool_calls), tool, tool, ...
        base = [m for m in st.session_state.messages
                if not (isinstance(m, AIMessage) and getattr(m, "tool_calls", None))
                and not isinstance(m, ToolMessage)]

        # Get the original AIMessage that had these tool calls
        ai_msg = next(
            (m for m in st.session_state.messages
             if isinstance(m, AIMessage) and getattr(m, "tool_calls", None)
             and {tc["id"] for tc in m.tool_calls} == {tc["id"] for tc in all_calls}),
            None
        )

        tool_msgs = [
            ToolMessage(content=results.get(tc["id"], "No result"), tool_call_id=tc["id"])
            for tc in all_calls
        ]

        # Rebuild: base + AIMessage + ToolMessages
        st.session_state.messages = base + ([ai_msg] if ai_msg else []) + tool_msgs
        st.session_state.pending_tool = None
        run_agent_step()


# ── UI ─────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-eyebrow">Powered by Mistral AI</div>
  <div class="hero-title">UrbanPulse<br>AI</div>
  <div class="hero-sub">weather · news · human-in-the-loop</div>
</div>
<div class="chip-row">
  <span class="chip chip-weather">☀ OpenWeather</span>
  <span class="chip chip-news">📰 Tavily Search</span>
  <span class="chip chip-ai">✦ Mistral AI</span>
</div>
""", unsafe_allow_html=True)

with st.form("query_form", clear_on_submit=True):
    query     = st.text_input("query", placeholder="e.g. Weather and latest news in Bengaluru?", label_visibility="collapsed")
    submitted = st.form_submit_button("Ask the Agent →")

if submitted and query.strip():
    st.session_state.pending_tool   = None
    st.session_state.weather_result = None
    st.session_state.news_result    = None
    st.session_state.final_answer   = None
    st.session_state.last_query     = query.strip()
    st.session_state.messages       = [
        {"role": "system", "content": "You are a helpful city assistant for India."},
        HumanMessage(content=query.strip()),
    ]
    with st.spinner("Thinking…"):
        run_agent_step()
    if not st.session_state.pending_tool and st.session_state.final_answer:
        st.session_state.history.append({"q": query.strip()})

# ── Approval ───────────────────────────────────────────────────────────────────
if st.session_state.pending_tool:
    info     = st.session_state.pending_tool
    readable = {"weather_tool": "🌦️ Weather", "news_tool": "📰 News"}.get(info["tool_name"], info["tool_name"])

    st.markdown(f"""
    <div class="approval-box">
      <div class="approval-label">⚡ Human Approval Required</div>
      <div class="approval-tool">{readable} Tool</div>
      <div class="approval-arg">city → {info['tool_arg']}</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("✓  Approve", use_container_width=True):
            with st.spinner("Running tool…"):
                approve_tool()
            if not st.session_state.pending_tool:
                st.session_state.history.append({"q": st.session_state.last_query})
            st.rerun()
    with col2:
        if st.button("✕  Deny", use_container_width=True):
            with st.spinner("Declining…"):
                run_agent_step(denied=True)
            if not st.session_state.pending_tool:
                st.session_state.history.append({"q": st.session_state.last_query})
            st.rerun()

# ── Results ────────────────────────────────────────────────────────────────────
if st.session_state.weather_result or st.session_state.news_result or st.session_state.final_answer:
    st.markdown('<div class="fancy-divider"><span>results</span></div>', unsafe_allow_html=True)

if st.session_state.weather_result:
    st.markdown(f"""
    <div class="result-card card-weather">
      <div class="card-tag">☀ Weather</div>
      <div class="card-body">{st.session_state.weather_result}</div>
    </div>""", unsafe_allow_html=True)

if st.session_state.news_result:
    st.markdown(f"""
    <div class="result-card card-news">
      <div class="card-tag">📰 Latest News</div>
      <div class="card-body">{st.session_state.news_result}</div>
    </div>""", unsafe_allow_html=True)

if st.session_state.final_answer:
    st.markdown(f"""
    <div class="result-card card-answer">
      <div class="card-tag">✦ Agent Response</div>
      <div class="card-body">{st.session_state.final_answer}</div>
    </div>""", unsafe_allow_html=True)

# ── History ────────────────────────────────────────────────────────────────────
if len(st.session_state.history) > 1:
    st.markdown('<div class="fancy-divider"><span>session history</span></div>', unsafe_allow_html=True)
    for item in reversed(st.session_state.history[:-1]):
        st.markdown(f"""
        <div class="hist-item">
          <span class="hist-q">Q</span>
          <span class="hist-text">{item['q']}</span>
        </div>""", unsafe_allow_html=True)