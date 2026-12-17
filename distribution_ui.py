"""Streamlit cross-platform draft and export panel."""
import json
import streamlit as st
from distribution_agent import distribution_pack

def show_distribution(account, url, topic, audience):
    st.subheader("Distribute this Reel")
    st.caption("Send relevant viewers to the original Instagram URL using tailored drafts. Nothing is published automatically.")
    benefit = st.text_input("What the viewer can learn or achieve", key="distribute_benefit")
    keywords = st.text_input("Relevant search keywords (comma separated)", value=topic, key="distribute_keywords")
    if st.button("Create distribution pack"):
        try:
            st.session_state["distribution_pack"] = (account, url, topic, audience, distribution_pack(account, url, topic, benefit, audience, keywords))
        except ValueError as exc:
            st.error(str(exc))
    saved = st.session_state.get("distribution_pack")
    if not saved or saved[:4] != (account, url, topic, audience):
        return
    pack = saved[4]
    st.markdown("**LinkedIn post**")
    st.code(pack["linkedin"], language=None)
    st.link_button("Open LinkedIn share composer", pack["linkedin_share_url"])
    st.markdown("**Pinterest Pin**")
    st.write(pack["pinterest"]["title"])
    st.code(pack["pinterest"]["description"], language=None)
    st.write("Destination: " + pack["destination"])
    st.caption(pack["pinterest"]["cover_suggestion"])
    st.markdown("**Instagram caption suggestion**")
    st.code(pack["instagram_caption"], language=None)
    st.markdown("**Community contribution**")
    st.code(pack["community_post"], language=None)
    st.download_button("Export distribution drafts", json.dumps(pack, ensure_ascii=False, indent=2), "distribution_pack.json", "application/json")
    st.caption(pack["review"])
