# Marketing AI Agent

**From a brand website to a complete, actionable marketing campaign.**

An AI-powered marketing assistant that transforms public website content into a coordinated digital marketing plan using **LangGraph**, **Google Gemini**, and **Streamlit**. Built as a portfolio project to demonstrate stateful LLM orchestration, website-grounded generation, prompt engineering, and an interactive AI application.

## Three workflows

Choose **Business Marketing**, **Instagram Creator**, or **Instagram Growth** from the sidebar. Both Instagram modes run without a Gemini API key.

### Instagram Growth: discovery and outreach workspace

- Search public web indexes for relevant Instagram profiles and Reels using DDGS. Results are unverified leads: topic-word matches are not popularity measurements. No account scraping or platform login.
- Review candidate links, save relevant opportunities, and track manual collaboration stages from review through completion.
- Create individual collaboration drafts in English or Lebanese Arabic based on a detail you personally verified and a mutually useful proposal. Nothing is sent automatically.
- Record actual follower snapshots and view net change, without assuming any one action caused growth.
- Prepare a content distribution pack from an existing Reel: LinkedIn post and share composer, Pinterest Pin title/description and destination link, community draft, and Instagram caption with relevant keywords. Review before posting; no social publishing API or search ranking guarantees.
- Promote existing content using an existing Reel or post link, Story and community-sharing drafts, an optional creator shoutout request and relevant public profile search leads. No new video or ad spend is required; sharing is manual and free shoutouts are not guaranteed.
- Export a private local log. SQLite stores data under `~/.marketing-ai-agent/growth.sqlite3`; no paid LLM API or cloud database is required. Use locally, not on an unauthenticated shared deployment.

For discovery, install `ddgs` and use the **Instagram Growth** mode or run:

```bash
python growth_agent.py --handle @creator --niche "AI education and AI agents" --audience "AI beginners and tech creators"
python -m unittest test_growth_agent -v
```

Web search may miss accounts or return no results. You can also add public Instagram URLs manually. This tool does not deliver followers, automate likes/follows/messages, buy followers, or guarantee growth.


### Instagram Growth Copilot

- Plan seven days of Reels, carousels and Stories with hooks, visual directions and CTAs.
- Generate Reel drafts tailored to creator language preferences; optionally refine them using a locally running Ollama model.
- Import your own per-Reel insights CSV and compare follower conversion, share/save rates and average watch percentage where available.
- Rank Reels by follows per 100 reached (minimum 100 reached, with the caveat that a small sample is not causal evidence).
- Discover candidate web research links through optional DDGS search. These are not automatically verified trends or Instagram popularity metrics.
- Download the plan, review it, and publish manually. No automatic engagement, follower purchases, messages or posting.

```mermaid
flowchart LR
  A[Creator profile and optional CSV] --> B[Performance analysis]
  B --> C[Growth recommendations]
  C --> D[Seven-day calendar]
  D --> E[Reel drafts]
  E --> F[Human review]
```

**Free CLI trial (standard library only):**

```bash
python creator_agent.py --handle @creator --niche "AI education" --language "Lebanese Arabic with English technical terms"
python -m unittest test_creator_agent -v
```

To use real account data, export or enter the Reel insights you have access to in the provided CSV template:

```csv
title,date,topic,reach,views,likes,comments,shares,saves,follows,avg_watch_seconds,duration_seconds
Example Reel,2026-12-01,AI agents,500,650,24,3,8,12,5,15,25
```

The row above is **synthetic**; replace it with your real insights. Leave unavailable metrics blank. The app does not authenticate to Meta, require social media credentials, or claim to know your live account data. Web research uses an optional external search provider; local script refinement requires Ollama and a downloaded model. Review factual claims and publish only with your own approval.

## What it does (Business Marketing)

Enter a brand website URL and generate seven connected marketing deliverables:

| Stage | Output |
| --- | --- |
| Brand analysis | Brand profile, offerings, positioning, audience and marketing opportunities |
| Strategy | Objectives, content pillars, engagement and conversion strategies, three campaign ideas |
| Social content | Five Reel ideas, five post ideas and five Story ideas with hooks, scripts or captions, and CTAs |
| Advertising | Three proposed ad campaigns with objectives, audiences, copy, headlines and visual concepts |
| Creative direction | Eight detailed image-generation prompts for branded social content |
| Editorial calendar | Seven-day Instagram content plan with daily goals, hooks and calls to action |
| Campaign blueprint | Consolidated campaign name, message, execution plan and suggested KPIs |

## Architecture

```mermaid
flowchart TD
    UI["Streamlit: website URL"] --> A["1. Website analysis"]
    A --> B["2. Marketing strategy"]
    B --> C["3. Social content"]
    C --> D["4. Advertising campaigns"]
    D --> E["5. Visual prompts"]
    E --> F["6. Editorial calendar"]
    F --> G["7. Final campaign blueprint"]
    G --> OUT["Streamlit: seven results tabs"]
```

The application uses a compiled, sequential LangGraph `StateGraph`. Each node reads the campaign state and returns a new field; the final node synthesizes the intermediate outputs. The typed state preserves the website URL, brand information, strategy, content, ads, visuals, calendar and final campaign.

### Website grounding and responsible generation

- Requests retrieves the submitted webpage; BeautifulSoup removes scripts, styles, noscript elements and SVGs before extracting text.
- The first LLM call analyzes up to 15,000 characters of extracted website text.
- Prompts instruct Gemini to distinguish website-supported facts from marketing interpretations and proposed offers.
- Later stages reuse the brand profile and relevant intermediate outputs rather than generating disconnected suggestions.
- The final blueprint distinguishes proposed KPIs from verified brand performance.

These are prompt-level safeguards, not an independent factual verification system. Outputs should be reviewed before publication or advertising.

## Technology stack

| Technology | Role |
| --- | --- |
| Python | Application logic and data processing |
| LangGraph | Seven-stage workflow and shared state |
| LangChain Google GenAI | Gemini model integration |
| Gemini | Brand analysis, planning and creative text generation |
| Requests + BeautifulSoup | Website retrieval and HTML extraction |
| Streamlit | Interactive web interface with seven output tabs |
| python-dotenv | Local environment configuration |

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/GhinwaFAKIH/marketing-ai-agent.git
cd marketing-ai-agent
python -m venv .venv
source .venv/bin/activate
```

On Windows, use `.venv\\Scripts\\activate` instead.

### 2. Install the application dependencies

```bash
python -m pip install streamlit langgraph langchain-google-genai requests beautifulsoup4 python-dotenv ddgs
```

The existing `requirements.txt` is an environment snapshot containing machine-specific Conda paths. The minimal installation above avoids those paths.

### 3. Configure Gemini

Create a local `.env` file in the project directory:

```dotenv
GOOGLE_API_KEY=your_google_api_key_here
```

Never commit your real API key. The current source configures `gemini-3.6-flash` in `agent.py`; if that model is unavailable to your account, choose a supported Gemini model there.

### 4. Launch the application

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit. Select Business Marketing, enter a public brand website URL and select **Generate Marketing Campaign**, or select Instagram Creator to create an editorial plan without a Gemini key.

## Project structure

```text
marketing-ai-agent/
├── app.py             # Streamlit interface and results tabs
├── agent.py           # Typed state, Gemini prompts and LangGraph workflow
├── creator_agent.py   # Creator strategy, analytics, research and planning
├── creator_ui.py      # Instagram Creator interface
├── growth_agent.py    # Public discovery, individual drafts, local SQLite tracking
├── growth_ui.py       # Discovery, collaboration queue and follower tracker
├── promotion_agent.py # Existing-content promotion campaign and discovery
├── promotion_ui.py    # Existing-content promotion panel
├── distribution_agent.py # Cross-platform drafts for existing Reels
├── distribution_ui.py # Review and share/export panel
├── test_distribution_agent.py # Distribution validation
├── test_promotion_agent.py # Offline promotion tests
├── test_growth_agent.py # Offline growth workflow tests
├── test_creator_agent.py # Offline regression tests
├── requirements.txt   # Original environment snapshot
├── .gitignore         # Excludes local secrets and virtual environments
└── README.md
```

## Example use case

A small e-commerce brand can submit its public homepage to obtain a draft audience profile, Instagram campaign concepts, proposed advertising copy, visual prompts and a one-week editorial calendar. The marketing team can then validate claims, refine the proposals and decide what to publish.

## Scope and next steps

- This is a local portfolio prototype, not an autonomous publishing or ad-buying service.
- The current workflow is sequential and generates text, including visual prompts; it does not generate image files, publish posts, purchase ads or measure campaign performance.
- Website extraction may be incomplete for JavaScript-heavy or inaccessible pages.
- API availability, latency and usage charges depend on the configured model and account.
- Before public deployment, add URL validation and network-access controls, error handling, automated tests, and stronger validation of generated claims.

## Author

**Ginwa Fakih, PhD in Computer Science** — AI agents, generative AI, knowledge graphs and semantic technologies.

[GitHub profile](https://github.com/GhinwaFAKIH)

