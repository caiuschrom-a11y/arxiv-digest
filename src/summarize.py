"""Summarize a paper's abstract for a non-specialist."""

from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


@dataclass
class Summary:
    one_line: str
    why_it_matters: str
    novelty: str             # incremental | meaningful | breakthrough | unclear
    audience_fit: float      # 0-1, given the subscriber's stated interests


PROMPT = """You summarize a research paper for a daily digest reader.

Output STRICT JSON:
{
  "one_line": "<= 90 chars",
  "why_it_matters": "<= 50 words; concrete, no breathless framing",
  "novelty": "incremental|meaningful|breakthrough|unclear",
  "audience_fit": 0.0-1.0
}

Rules:
- Don't oversell. If it's a minor result, say so.
- "breakthrough" is RARE. Default to "incremental" or "meaningful".
- Audience fit is from the subscriber's profile vs the paper's topic.
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def summarize(*, title: str, abstract: str, subscriber_profile: str = "",
               client: OpenAI | None = None) -> Summary:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    user = f"""Title: {title}

Abstract: {abstract[:5000]}

Subscriber profile (if given):
{subscriber_profile or '(none — assume technical generalist)'}"""

    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": user}],
        max_tokens=400, temperature=0.0,
        response_format={"type": "json_object"},
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return Summary(
        one_line=str(data.get("one_line", ""))[:120],
        why_it_matters=str(data.get("why_it_matters", ""))[:300],
        novelty=str(data.get("novelty", "unclear")),
        audience_fit=float(data.get("audience_fit", 0.0)),
    )
