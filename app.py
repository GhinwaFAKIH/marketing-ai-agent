import streamlit as st
from dotenv import load_dotenv

load_dotenv()



st.set_page_config(
    page_title="AI Marketing Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("Marketing AI Agent")

mode = st.sidebar.radio("Choose a workflow", ["Business Marketing", "Instagram Creator", "Instagram Growth"])

if mode == "Instagram Growth":
    from growth_ui import show_growth
    show_growth()
elif mode == "Instagram Creator":
    from creator_ui import show_creator
    show_creator()
else:
    st.write(
        "Enter a brand website and let the AI create "
        "a complete marketing campaign."
    )

    website_url = st.text_input(
        "🌐 Brand Website",
        "https://rachasuzi.com/"
    )

    if st.button("🚀 Generate Marketing Campaign"):

        if not website_url:
            st.error("Please enter a website URL.")
            st.stop()

        with st.spinner(
            "Analyzing the website and creating your campaign..."
        ):

            from agent import marketing_agent
            result = marketing_agent.invoke({
                "website_url": website_url
            })

        st.success("Marketing campaign generated!")

        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
            "🏷️ Brand",
            "🎯 Strategy",
            "📱 Content",
            "📢 Ads",
            "🎨 Visuals",
            "📅 Calendar",
            "🚀 Final Campaign"
        ])

        with tab1:
            st.markdown(result["brand_info"])

        with tab2:
            st.markdown(result["strategy"])

        with tab3:
            st.markdown(result["content"])

        with tab4:
            st.markdown(result["ads"])

        with tab5:
            st.markdown(result["visuals"])

        with tab6:
            st.markdown(result["calendar"])

        with tab7:
            st.markdown(result["final_campaign"])

