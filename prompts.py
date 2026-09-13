STRATEGY_PROMPT = """
You are an expert marketing strategist.

Analyze the following business:

Business:
{business}

Product/service:
{product}

Target audience:
{audience}

Marketing goal:
{goal}

Tone:
{tone}

Create a concise marketing strategy containing:

1. Target audience
2. Customer pain points
3. Unique value proposition
4. Main marketing message
5. Three campaign ideas
6. Recommended call-to-action

Keep the explanation practical and easy to understand.
"""

CONTENT_PROMPT = """
You are a social media marketing expert.

Business:
{business}

Product/service:
{product}

Target audience:
{audience}

Marketing goal:
{goal}

Tone:
{tone}

Create:

1. One Instagram caption
2. Three Instagram Reel ideas
3. Three Instagram Story ideas
4. Five attention-grabbing hooks
5. Three calls-to-action

Make the content engaging, natural and suitable for the target audience.
"""

ADS_PROMPT = """
You are an advertising copywriter.

Business:
{business}

Product/service:
{product}

Target audience:
{audience}

Marketing goal:
{goal}

Tone:
{tone}

Create three different advertisements.

For each advertisement provide:

- Headline
- Primary text
- Short description
- Call-to-action

Make each version different:
1. Emotional
2. Direct and sales-focused
3. Creative and engaging
"""

VISUAL_PROMPT = """
You are an AI image prompt specialist for marketing.

Based on this campaign:

Business:
{business}

Product/service:
{product}

Target audience:
{audience}

Marketing message:
{strategy}

Create three detailed prompts for an AI image generator.

Each prompt should describe:

- Main subject
- Environment
- Composition
- Lighting
- Style
- Mood
- Camera perspective
- Social media format

The images should look professional and suitable for advertising.
"""

CALENDAR_PROMPT = """
You are a social media strategist.

Business:
{business}

Product/service:
{product}

Target audience:
{audience}

Marketing goal:
{goal}

Strategy:
{strategy}

Content created:
{content}

Create a 7-day social media content calendar.

For each day provide:

- Day
- Platform
- Content type
- Topic
- Hook
- CTA

Use a mixture of:
Instagram posts
Reels
Stories
Educational content
Promotional content
Engagement content
"""
