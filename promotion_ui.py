"""Streamlit panel for sharing existing content with relevant audiences."""
import streamlit as st
from promotion_agent import campaign, find_promotion_leads

def show_promotion(account, audience, store):
    st.subheader("Promote an existing Reel")
    st.caption("No new recording or ad spend required. Find leads and generate drafts; you review and share manually.")
    with st.form("existing_reel_promo"):
        url = st.text_input("Link to your existing Reel or post")
        topic = st.text_input("Topic", "AI agents")
        benefit = st.text_input("What viewers learn", "understand practical AI agents")
        target = st.text_input("Who it helps", audience)
        lang = st.radio("Draft language", ["English", "Lebanese Arabic"], horizontal=True)
        submitted = st.form_submit_button("Create promotion campaign", type="primary")
    if submitted:
        try:
            plan = campaign(account, url, topic, benefit, target, lang)
            st.session_state["promo_plan"] = (account, topic, target, plan)
            st.session_state.pop("promo_leads", None)
        except ValueError as exc:
            st.error(str(exc))
    saved = st.session_state.get("promo_plan")
    if not saved or saved[0] != account:
        return
    _, topic, target, plan = saved
    st.link_button("Open existing post", plan["post_url"])
    for label, key in [("Story caption", "story"), ("Community contribution", "community_share"), ("Optional creator share request", "shoutout_draft")]:
        st.markdown(f"**{label}**")
        st.code(plan[key], language=None)
    st.write("Campaign checklist")
    for step in plan["steps"]:
        st.write("• " + step)
    if st.button("Discover community and share opportunities"):
        try:
            with st.spinner("Finding public search leads..."):
                st.session_state["promo_leads"] = (account, find_promotion_leads(account, topic, target))
        except Exception:
            st.error("Search unavailable. You can still use the drafts and the collaboration queue.")
    found = st.session_state.get("promo_leads")
    if found and found[0] == account:
        result = found[1]
        if result["failed_queries"]:
            st.warning("One or more search queries failed.")
        if not result["leads"]:
            st.info("No indexed profile matches. Try another topic or add a lead to the collaboration queue.")
        for i, lead in enumerate(result["leads"]):
            with st.container(border=True):
                st.write(lead["title"] or lead["url"])
                st.link_button("Review public profile", lead["url"])
                st.caption(lead["snippet"])
                st.write("Unverified lead — no evidence of free shoutout availability.")
                if st.button("Save promotion lead", key=f"promosave{i}"):
                    if any(x["url"] == lead["url"] for x in store.leads(account)):
                        st.info("Already in your queue.")
                    else:
                        store.save_lead(account, lead["url"], lead["title"])
                        st.success("Saved to the collaboration queue.")

    from distribution_ui import show_distribution
    show_distribution(account, plan["post_url"], topic, target)
