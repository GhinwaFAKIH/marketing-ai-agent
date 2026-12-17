"""Draft a no-new-content promotion plan using an existing Instagram post."""
from growth_agent import instagram_link, normalize_handle, assess

def campaign(handle, post_url, topic, benefit, audience, language="English"):
    account = normalize_handle(handle)
    parsed = instagram_link(post_url)
    if not parsed or parsed[0] != "post":
        raise ValueError("Paste your existing Instagram Reel or post URL.")
    topic, benefit, audience = (value.strip() for value in (topic, benefit, audience))
    if not all((topic, benefit, audience)):
        raise ValueError("Enter the topic, viewer benefit and target audience.")
    url = parsed[1]
    if language == "Lebanese Arabic":
        story = f"إذا مهتمّين بـ {topic}، هيدا الفيديو بيساعدكن بـ {benefit}. تابعوني عـ @{account} للمزيد! {url}"
        share = f"حضّرت فيديو عن {topic}. بيفيد الناس يلي بدن {benefit}. إذا مسموح مشاركة المحتوى هون، هيدا الرابط: {url}"
        request = (f"مرحبا! عندي فيديو عن {topic} بيساعد الجمهور بـ {benefit}. "
                   f"إذا بتشوفوا إنو مناسب لجمهوركن، بتحبّوا تشاركوه بالـ Story مع ذكر @{account}؟ "
                   f"{url}\nشكراً، وطبعاً ما في أي التزام.")
    else:
        story = f"Interested in {topic}? This video helps you {benefit}. Follow @{account} for more. {url}"
        share = f"I made a short video about {topic} that helps viewers {benefit}. If sharing resources is welcome here: {url}"
        request = (f"Hi! I have an existing video about {topic} that helps viewers {benefit}. "
                   f"If it's a good fit for your audience, would you consider sharing it in a Story with credit to @{account}? "
                   f"{url}\nNo pressure at all—thank you!")
    return {"post_url": url, "story": story, "community_share": share, "shoutout_draft": request,
            "steps": [
                "Pin this existing post if it represents your page well.",
                "Reshare the existing post to your own Story with the suggested caption.",
                "Share once in a relevant community only if its rules permit self-promotion.",
                "Ask a relevant creator who welcomes shares or collaborations for an optional Story mention.",
                "Record follower count now and after 72 hours. Do not assume all changes came from this campaign."
            ]}

def find_promotion_leads(handle, topic, audience, search=None, limit=12):
    normalize_handle(handle)
    topic, audience = topic.strip()[:160], audience.strip()[:160]
    if not topic or not audience:
        raise ValueError("Enter a topic and audience.")
    if search is None:
        from ddgs import DDGS
        search = DDGS(timeout=10).text
    queries = [f"site:instagram.com {topic} {audience} community creator feature",
               f"site:instagram.com {topic} community share tutorials collaboration"]
    leads, failures = {}, 0
    for q in queries:
        try:
            for row in search(q, max_results=10):
                lead = assess(row.get("href", row.get("url", "")), str(row.get("title", "")),
                              str(row.get("body", "")), topic, audience, handle)
                if lead and lead["kind"] == "profile" and lead["score"]:
                    lead["suggested_action"] = "Review community rules and look for permission to share or request a mention."
                    if lead["url"] not in leads or leads[lead["url"]]["score"] < lead["score"]:
                        leads[lead["url"]] = lead
        except Exception:
            failures += 1
    return {"leads": sorted(leads.values(), key=lambda x: (-x["score"], x["url"]))[:max(0, min(30, limit))],
            "failed_queries": failures}
