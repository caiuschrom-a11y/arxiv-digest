# arxiv-digest

Daily arXiv + PubMed research digest. Subscriber gets summaries of
new papers in their subfield, scored for relevance + novelty. For
researchers, journalists, deep-tech VCs.

## Pricing

- **$15/mo** individual subscriber
- **$99/mo** lab / research team
- **$1,499/mo** white-label for newsletter publishers

## Run

```powershell
cd C:\openclaw-products\arxiv-digest
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

arxiv digest \
  --query "cat:cs.AI AND ti:agent" \
  --profile "interested in agentic systems, planning, evaluation" \
  --min-fit 0.5 \
  --out digests/2026-04-29.md
```

## Roadmap
- [ ] PubMed integration (currently arXiv-only)
- [ ] PDF fetch + full-text summarization (vs abstract-only)
- [ ] Citation-graph context (which paper does this build on?)
- [ ] Author tracking (alert when X publishes new work)
