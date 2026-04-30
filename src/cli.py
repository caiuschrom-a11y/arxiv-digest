"""arxiv-digest CLI."""

from __future__ import annotations

from pathlib import Path

import click

from .fetch import fetch_arxiv
from .summarize import summarize


@click.group()
def cli() -> None:
    """Daily arXiv + PubMed digest."""


@cli.command()
@click.option("--query", required=True, help="arXiv query, e.g. cat:cs.AI AND ti:agent")
@click.option("--profile", default="", help="Subscriber profile for relevance scoring")
@click.option("--min-fit", type=float, default=0.5, show_default=True)
@click.option("--out", type=click.Path(path_type=Path), required=True)
def digest(query: str, profile: str, min_fit: float, out: Path) -> None:
    """Build today's digest."""
    papers = fetch_arxiv(query=query)
    if not papers:
        click.echo("(no papers)")
        return

    out.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Daily research digest\n"]
    kept = 0
    for p in papers:
        try:
            s = summarize(title=p.title, abstract=p.abstract, subscriber_profile=profile)
        except Exception as e:
            click.echo(f"  ERROR {p.title[:40]}: {e}", err=True)
            continue
        if s.audience_fit < min_fit:
            continue
        kept += 1
        lines.append(f"## [{s.novelty}] {p.title}")
        lines.append(f"_{s.one_line}_\n")
        lines.append(f"**Why it matters:** {s.why_it_matters}\n")
        lines.append(f"Authors: {', '.join(p.authors[:5])}")
        lines.append(f"[{p.url}]({p.url})\n")
    out.write_text("\n".join(lines), encoding="utf-8")
    click.echo(f"wrote {kept}/{len(papers)} papers → {out}")


if __name__ == "__main__":
    cli()
