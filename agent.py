from dotenv import load_dotenv
load_dotenv()

import requests
from bs4 import BeautifulSoup
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI


# =========================
# STATE
# =========================

class MarketingState(TypedDict, total=False):
    website_url: str
    brand_info: str
    strategy: str
    content: str
    ads: str
    visuals: str
    calendar: str
    final_campaign: str


# =========================
# LLM
# =========================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.7
)


# =========================
# HELPER
# =========================

def extract_text(result):
    """
    Convert Gemini's response into plain text.
    """

    content = result.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict) and item.get("type") == "text"
        )

    return str(content)


# =========================
# WEBSITE ANALYSIS
# =========================

def analyze_website(state: MarketingState):

    url = state["website_url"]

    response = requests.get(
        url,
        timeout=15,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    response.raise_for_status()

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    for element in soup([
        "script",
        "style",
        "noscript",
        "svg"
    ]):
        element.decompose()

    text = soup.get_text(
        separator=" ",
        strip=True
    )

    text = text[:15000]

    prompt = f"""
You are a professional marketing strategist.

Analyze the following website.

Website:
{url}

Website content:
{text}

Create a structured brand profile containing:

1. Brand name
2. Products/services
3. Main product categories
4. Target audience
5. Brand positioning
6. Brand personality
7. Tone of voice
8. Key selling points
9. Possible customer needs
10. Marketing opportunities

IMPORTANT:

Only present information directly supported by the website as FACTS.

If something is an interpretation, clearly label it as:
"Marketing interpretation"

Do NOT invent:

- discounts
- promotions
- free shipping
- customer reviews
- ratings
- sales numbers
- revenue
- guarantees
- product benefits
- prices that are not present
- demographic information that is not supported

Separate factual information from marketing suggestions.
"""

    result = llm.invoke(prompt)

    return {
        "brand_info": extract_text(result)
    }


# =========================
# STRATEGY
# =========================

def create_strategy(state: MarketingState):

    prompt = f"""
You are a senior digital marketing strategist.

Based on this brand information:

{state["brand_info"]}

Create a practical marketing strategy.

Include:

- Marketing objective
- Target audience
- Positioning
- Content pillars
- Instagram strategy
- Engagement strategy
- Conversion strategy
- 3 campaign ideas
- Recommended calls-to-action

IMPORTANT:

Do not present invented information as fact.

If you propose a discount, promotion, free shipping,
or special offer, clearly label it as:

"PROPOSED MARKETING IDEA"

Do not claim that the brand currently offers it.

Keep the strategy practical for a small e-commerce brand.
"""

    result = llm.invoke(prompt)

    return {
        "strategy": extract_text(result)
    }


# =========================
# CONTENT
# =========================

def create_content(state: MarketingState):

    prompt = f"""
You are a social media content strategist.

Brand information:

{state["brand_info"]}

Marketing strategy:

{state["strategy"]}

Create:

5 Instagram Reel ideas
5 Instagram post ideas
5 Instagram Story ideas

For each Reel include:

- Hook
- Concept
- Short script
- CTA

For posts include:

- Topic
- Caption idea
- CTA

For Stories include:

- Story concept
- Text
- Interaction idea
- CTA

Keep the content aligned with the brand's identity.

Do not invent factual claims about the products.

If you suggest a promotional offer, clearly label it as
a proposed idea rather than an existing offer.
"""

    result = llm.invoke(prompt)

    return {
        "content": extract_text(result)
    }


# =========================
# ADS
# =========================

def create_ads(state: MarketingState):

    prompt = f"""
You are an advertising specialist.

Brand:

{state["brand_info"]}

Strategy:

{state["strategy"]}

Create 3 advertising campaigns.

For each campaign provide:

- Campaign objective
- Target audience
- Ad concept
- Primary text
- Headline
- CTA
- Suggested visual

IMPORTANT:

Do not invent product claims.

Do not claim that the brand has:

- discounts
- free shipping
- reviews
- ratings
- guarantees
- special promotions

unless explicitly supported by the brand information.

If you recommend an offer, label it:

"PROPOSED OFFER"

Make the advertisements realistic and suitable for Instagram.
"""

    result = llm.invoke(prompt)

    return {
        "ads": extract_text(result)
    }


# =========================
# VISUALS
# =========================

def create_visuals(state: MarketingState):

    prompt = f"""
You are a creative director.

Brand:

{state["brand_info"]}

Content:

{state["content"]}

Create 8 detailed AI image-generation prompts
for social-media marketing.

The prompts should include:

- Product placement
- Background
- Lighting
- Composition
- Mood
- Photography style
- Instagram-friendly format

Keep the visual identity consistent with the brand.

Do not invent factual product characteristics.
Focus on visual storytelling.
"""

    result = llm.invoke(prompt)

    return {
        "visuals": extract_text(result)
    }


# =========================
# CALENDAR
# =========================

def create_calendar(state: MarketingState):

    prompt = f"""
Create a 7-day Instagram marketing calendar.

Brand:

{state["brand_info"]}

Content ideas:

{state["content"]}

For each day provide:

Day
Content type
Topic
Hook
CTA
Goal

Balance:

- Awareness
- Engagement
- Product discovery
- Trust
- Conversion

Do not invent promotions or factual claims.

If a promotional idea is suggested, label it clearly
as a proposed marketing idea.
"""

    result = llm.invoke(prompt)

    return {
        "calendar": extract_text(result)
    }


# =========================
# FINAL CAMPAIGN
# =========================

def create_final_campaign(state: MarketingState):

    prompt = f"""
You are the final marketing campaign manager.

Create one complete marketing campaign for this brand.

BRAND:
{state["brand_info"]}

STRATEGY:
{state["strategy"]}

CONTENT:
{state["content"]}

ADS:
{state["ads"]}

VISUALS:
{state["visuals"]}

CALENDAR:
{state["calendar"]}

Produce a concise campaign blueprint containing:

1. Campaign name
2. Campaign objective
3. Target audience
4. Core message
5. Main offer/message
6. Instagram strategy
7. Ad strategy
8. Visual direction
9. 7-day execution plan
10. KPIs to monitor

IMPORTANT:

Separate:

FACTS
from
MARKETING PROPOSALS.

Never present an invented discount, promotion,
shipping policy, rating, review, sales number,
or customer statistic as a fact.

For KPIs, provide suggested metrics or benchmarks,
not claims about the brand's actual performance.

Make the campaign realistic and actionable.
"""

    result = llm.invoke(prompt)

    return {
        "final_campaign": extract_text(result)
    }


# =========================
# LANGGRAPH
# =========================

builder = StateGraph(MarketingState)

builder.add_node(
    "analyze_website",
    analyze_website
)

builder.add_node(
    "strategy",
    create_strategy
)

builder.add_node(
    "content",
    create_content
)

builder.add_node(
    "ads",
    create_ads
)

builder.add_node(
    "visuals",
    create_visuals
)

builder.add_node(
    "calendar",
    create_calendar
)

builder.add_node(
    "final_campaign",
    create_final_campaign
)


# =========================
# WORKFLOW
# =========================

builder.add_edge(
    START,
    "analyze_website"
)

builder.add_edge(
    "analyze_website",
    "strategy"
)

builder.add_edge(
    "strategy",
    "content"
)

builder.add_edge(
    "content",
    "ads"
)

builder.add_edge(
    "ads",
    "visuals"
)

builder.add_edge(
    "visuals",
    "calendar"
)

builder.add_edge(
    "calendar",
    "final_campaign"
)

builder.add_edge(
    "final_campaign",
    END
)


# =========================
# COMPILE AGENT
# =========================

marketing_agent = builder.compile()


