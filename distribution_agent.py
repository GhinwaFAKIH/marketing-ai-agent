"""Create cross-platform promotion drafts for an existing public Instagram post."""
from urllib.parse import urlencode
from growth_agent import instagram_link, normalize_handle

def distribution_pack(handle, post_url, topic, benefit, audience, keywords=""):
    account = normalize_handle(handle)
    parsed = instagram_link(post_url)
    if not parsed or parsed[0] != "post":
        raise ValueError("Provide the public Instagram post or Reel URL.")
    topic, benefit, audience = [s.strip() for s in (topic, benefit, audience)]
    if not all((topic, benefit, audience)):
        raise ValueError("Topic, viewer benefit and audience are required.")
    url = parsed[1]
    terms = list(dict.fromkeys(x.strip() for x in keywords.split(",") if x.strip()))[:8]
    return {
        "destination": url,
        "linkedin": (f"{topic}\n\nI shared a short video on @"+account+
                     f" for {audience} who want to {benefit}.\n\n"
                     f"Watch the existing Reel: {url}\n\n"
                     "What would you like to explore next?"),
        "linkedin_share_url": "https://www.linkedin.com/sharing/share-offsite/?" + urlencode({"url":url}),
        "pinterest": {"title": topic[:100], "description": (f"A short tutorial for {audience}: {benefit}. "
                     f"Watch the original video from @{account}. " + " ".join(terms))[:500],
                     "destination_url": url,
                     "cover_suggestion": f"Reuse a clear frame from your own video, with readable text: {topic}"},
        "instagram_caption": f"{topic}\n\nFor {audience}: learn to {benefit}.\n\nFollow @{account} for more tutorials." +
                             ("\n\nRelated topics: " + ", ".join(terms) if terms else ""),
        "community_post": f"I made this short video on {topic} for {audience}, to help them {benefit}. "
                          f"Sharing in case it's useful: {url}",
        "keywords": terms,
        "search_query": f'site:instagram.com/reel/ "{topic}"',
        "review": "Verify every factual claim and confirm the captions match the original video. Use an owned image for Pinterest and share in communities only where allowed. No automatic publishing or guarantee of indexing or reach."
    }
