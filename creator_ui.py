"""Streamlit panel for the Instagram creator mode."""
import json
import streamlit as st
from creator_agent import parse_insights, run_creator, refine_with_ollama, discover_sources

def show_creator():
    st.header("Instagram Growth Copilot")
    st.caption("Plan original content, measure follower conversion, and improve the next experiment. No automatic engagement or publishing.")
    st.download_button("CSV template", "title,date,topic,reach,views,likes,comments,shares,saves,follows,avg_watch_seconds,duration_seconds\n", "reel_insights_template.csv", "text/csv")
    with st.form("creator_profile"):
        a, b = st.columns(2)
        with a:
            handle = st.text_input("Instagram handle", value="@creator")
            niche = st.text_input("Content niche", value="AI education and AI agents")
            audience = st.text_input("Target audience", value="Beginners and tech-curious professionals")
        with b:
            language = st.text_input("Narration language", value="Lebanese Arabic with English technical terms")
            branding = st.text_input("Visual style", value="Light purple; large English subtitles")
            follower_text = st.text_input("Current followers (optional)", placeholder="Enter your latest count")
        notes = st.text_area("Research or source notes (optional)", placeholder="Add verified links, competitor examples, or observations. These notes are used by optional Ollama refinement, not claimed as verified trends.")
        st.markdown("**Optional Reel insights CSV** — leave blanks for unavailable metrics.")
        file = st.file_uploader("Upload your own Reel insights", type=["csv"], help="Data is processed in your running application; no automatic Meta login.")
        submit = st.form_submit_button("Generate seven-day growth plan", type="primary")
    if submit:
        try:
            followers = int(follower_text.strip()) if follower_text.strip() else None
            if followers is not None and followers < 0:
                raise ValueError("Follower count must be non-negative.")
            rows = parse_insights(file.getvalue().decode("utf-8-sig")) if file else []
            st.session_state["creator_result"] = run_creator(dict(handle=handle, niche=niche, audience=audience,
                language=language, branding=branding, followers=followers, analytics=rows, evidence_notes=notes), use_langgraph=True)
            st.session_state.pop("creator_refinement", None)
        except (ValueError, UnicodeDecodeError) as e:
            st.error(str(e))
    result = st.session_state.get("creator_result")
    if not result:
        return
    baseline = result["baseline"]
    with st.expander("Optional web research"):
        st.caption("Search for candidate sources about your niche (not Instagram popularity data). Review links and verify dates and claims before using them.")
        if st.button("Discover research links"):
            try:
                st.session_state["creator_sources"] = discover_sources(result.get("niche", "AI education"))
            except Exception:
                st.error("Research search unavailable. Install ddgs or try again later; your plan still works.")
        for source in st.session_state.get("creator_sources", []):
            st.write(source["title"])
            st.write(source["url"])
            st.caption(source["snippet"])
    st.subheader("Account baseline")
    cols = st.columns(3)
    for col, (label, key) in zip(cols, [("Followers", "follower_snapshot"), ("Imported Reels", "reel_count"), ("Median follows / 100 reached", "median_follow_rate")]):
        val = baseline[key]
        col.metric(label, "Unknown" if val is None else val)
    if not baseline["reel_count"]:
        st.info("No live account metrics. The plan is a starting hypothesis, not an account performance audit.")
    elif baseline["scored_reels"]:
        st.dataframe(baseline["scored_reels"], hide_index=True)
    st.subheader("Growth recommendations")
    for item in result["recommendations"]:
        st.markdown("- " + item)
    st.subheader("Seven-day content plan")
    st.dataframe(result["calendar"], hide_index=True, use_container_width=True)
    st.subheader("Reel drafts")
    for script in result["scripts"]:
        with st.expander(f"Day {script['day']}: {script['hook']}"):
            st.write(script["draft"])
            st.markdown("**Screen plan:** " + script["screen_plan"])
            st.markdown("**Captions:** " + script["subtitles"])
            st.markdown("**Visual style:** " + script["branding"])
            st.write(script["caption"])
    st.download_button("Download plan (JSON)", json.dumps(result, ensure_ascii=False, indent=2), "creator_plan.json", "application/json", help="Contains your entered account data; keep it private if needed.")
    model = st.text_input("Optional local Ollama model", value="llama3.2")
    if st.button("Refine scripts using local Ollama"):
        try:
            with st.spinner("Generating fresh script drafts locally..."):
                st.session_state["creator_refinement"] = refine_with_ollama(result, model)
        except Exception:
            st.error("Local Ollama could not respond. Start Ollama and pull the selected model, or use the free planning drafts above.")
    if "creator_refinement" in st.session_state:
        st.markdown(st.session_state["creator_refinement"])
    st.caption(result["review"])
