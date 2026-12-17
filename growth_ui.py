"""Local Streamlit growth operations dashboard."""
import json
from datetime import date
import streamlit as st
from growth_agent import (GrowthStore, STATUSES, normalize_handle, discover,
                          draft_collaboration, action_plan)

def show_growth():
    st.header("Instagram Growth")
    st.caption("Find public opportunities, review them, plan collaborations and track real follower changes. Nothing is sent or posted automatically.")
    a, b = st.columns(2)
    with a:
        handle = st.text_input("Instagram username", "@creator", key="growth_handle")
        niche = st.text_input("Content niche", "AI education and AI agents", key="growth_niche")
    with b:
        audience = st.text_input("Target audience", "AI beginners and tech creators", key="growth_audience")
    try:
        account = normalize_handle(handle)
    except ValueError as exc:
        st.error(str(exc))
        return
    store = GrowthStore()
    scope = (account, niche, audience)
    find, promote, outreach, tracker = st.tabs(["Discover opportunities", "Promote existing content", "Collaboration queue", "Follower tracker"])
    with promote:
        from promotion_ui import show_promotion
        show_promotion(account, audience, store)
    with find:
        if st.button("Find relevant creators and Reels", type="primary"):
            try:
                with st.spinner("Searching public web indexes..."):
                    st.session_state["growth_discovery"] = (scope, discover(account, niche, audience))
            except Exception:
                st.error("Search unavailable. Install ddgs, try again later, or add a public link in the collaboration queue.")
        cached = st.session_state.get("growth_discovery")
        result = cached[1] if cached and cached[0] == scope else {"leads": [], "warnings": []}
        for warning in result["warnings"]:
            st.warning(warning)
        if cached and cached[0] == scope and not result["leads"]:
            st.info("No matching indexed links found. Try a narrower niche or add a link manually.")
        st.caption("Scores count matching topic words, not followers, engagement, or verified creator quality. Open each link yourself.")
        for i, row in enumerate(result["leads"]):
            with st.container(border=True):
                st.write(row["title"] or row["url"])
                st.link_button("Open public Instagram link", row["url"])
                st.caption(row["snippet"])
                st.write(f"Topic matches: {', '.join(row['matched_terms'])} · {row['kind']} · Unverified")
                st.write(row["suggested_action"])
                if st.button("Save for review", key=f"save_growth_{i}"):
                    if any(x["url"] == row["url"] for x in store.leads(account)):
                        st.info("Already in your queue; existing notes and status preserved.")
                    else:
                        store.save_lead(account, row["url"], row["title"])
                        st.success("Saved to your local queue.")
        st.subheader("Daily growth actions")
        st.dataframe(action_plan(niche, audience, result["leads"]), hide_index=True)
    with outreach:
        queue = store.leads(account)
        with st.form("manual_growth_lead"):
            url = st.text_input("Public Instagram profile or Reel URL")
            title = st.text_input("Creator or post name")
            obs = st.text_area("Verified detail (optional)", help="Add only what you actually saw.")
            if st.form_submit_button("Add or update lead"):
                try:
                    from growth_agent import instagram_link
                    parsed = instagram_link(url)
                    existing = next((x for x in queue if parsed and x["url"] == parsed[1]), None)
                    store.save_lead(account, url, title, obs, existing["status"] if existing else "To review")
                    st.success("Saved.")
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        if queue:
            selected = st.selectbox("Choose a lead", queue, format_func=lambda x: x["title"] or x["url"])
            st.link_button("Review on Instagram", selected["url"])
            with st.form(f"update_{selected['url']}"):
                detail = st.text_area("Verified detail", value=selected["observation"])
                status = st.selectbox("Status (manual)", STATUSES, index=STATUSES.index(selected["status"]))
                if st.form_submit_button("Update status and notes"):
                    store.save_lead(account, selected["url"], selected["title"], detail, status)
                    st.rerun()
            st.subheader("Personalized collaboration draft")
            creator = st.text_input("Creator's name", value=selected["title"], key=f"name_{selected['url']}")
            idea = st.text_input("Your mutually useful Reel idea", key=f"idea_{selected['url']}")
            lang = st.radio("Message language", ["English", "Lebanese Arabic"], horizontal=True)
            if st.button("Generate one draft"):
                try:
                    st.session_state["growth_draft"] = (account, selected["url"], draft_collaboration(account, creator, selected["observation"], idea, lang))
                except ValueError as exc:
                    st.error(str(exc))
            draft = st.session_state.get("growth_draft")
            if draft and draft[:2] == (account, selected["url"]):
                st.code(draft[2], language=None)
                st.caption("Review and personalize before sending manually; do not contact someone who declined.")
            st.dataframe(queue, hide_index=True)
        else:
            st.info("Save a search lead or add a public link to start your queue.")
    with tracker:
        with st.form("follower_snapshot"):
            day = st.date_input("Snapshot date", max_value=date.today())
            count_text = st.text_input("Actual follower count", placeholder="Enter count from Instagram")
            if st.form_submit_button("Save follower snapshot"):
                try:
                    store.snapshot(account, day, int(count_text.strip()))
                    st.success("Saved.")
                except ValueError as exc:
                    st.error(str(exc))
        history = store.history(account)
        if history:
            st.metric("Latest recorded followers", history[-1]["followers"], history[-1]["net_change"])
            st.line_chart(history, x="date", y="followers")
            st.dataframe(history, hide_index=True)
            st.caption("Net change is not attributable to any particular outreach or Reel without additional evidence.")
        st.download_button("Export local growth log", json.dumps({"leads": store.leads(account), "followers": history}, ensure_ascii=False, indent=2), "growth_log.json", "application/json")
