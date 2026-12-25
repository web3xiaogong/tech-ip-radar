"""Content export engine — transforms generated content into publishable formats."""
from typing import Dict, Optional
from datetime import datetime


def export_markdown(title: str, full_text: str, metadata: Optional[Dict] = None) -> str:
    """Export as clean Markdown with optional YAML frontmatter."""
    lines = []
    if metadata:
        lines.append("---")
        for k, v in metadata.items():
            lines.append(f"{k}: {v}")
        lines.append("---")
        lines.append("")
    lines.append(full_text)
    return "\n".join(lines)


def export_zhihu_draft(title: str, full_text: str) -> str:
    """Export formatted for Zhihu article editor (HTML-like)."""
    paragraphs = full_text.split("\n")
    html_parts = []
    for p in paragraphs:
        p = p.strip()
        if not p:
            continue
        if p.startswith("# "):
            html_parts.append(f"<h1>{p[2:]}</h1>")
        elif p.startswith("## "):
            html_parts.append(f"<h2>{p[3:]}</h2>")
        elif p.startswith("### "):
            html_parts.append(f"<h3>{p[4:]}</h3>")
        elif p.startswith("> "):
            html_parts.append(f"<blockquote>{p[2:]}</blockquote>")
        elif p.startswith("- "):
            html_parts.append(f"<li>{p[2:]}</li>")
        elif p.startswith("```"):
            continue
        else:
            html_parts.append(f"<p>{p}</p>")
    return "\n".join(html_parts)


def export_x_thread(title: str, full_text: str) -> str:
    """Export as X/Twitter thread format with numbered tweets."""
    # If already in thread format (numbered), return as-is
    if full_text.strip().startswith("1/"):
        return full_text

    # Split into tweet-sized chunks
    paragraphs = [p.strip() for p in full_text.split("\n") if p.strip()]
    tweets = []
    current = ""

    for p in paragraphs:
        # Skip markdown headers syntax
        if p.startswith("#"):
            p = p.lstrip("#").strip()

        if len(current) + len(p) + 2 > 270:
            if current:
                tweets.append(current.strip())
            current = p
        else:
            current = f"{current}\n{p}" if current else p

    if current:
        tweets.append(current.strip())

    # Number the tweets
    return "\n\n".join(f"{i+1}/{len(tweets)} {t}" for i, t in enumerate(tweets))


def export_xiaohongshu(title: str, full_text: str) -> str:
    """Export formatted for Xiaohongshu (compact, with emoji-style markers)."""
    lines = full_text.split("\n")
    result = []
    result.append(title)
    result.append("")

    for line in lines:
        line = line.strip()
        if not line:
            result.append("")
        elif line.startswith("# ") or line.startswith("## "):
            result.append(line.lstrip("#").strip())
        elif line.startswith("- "):
            result.append(line)
        elif line.startswith("> "):
            result.append(line[2:])
        else:
            result.append(line)

    return "\n".join(result)


def export_plain_text(title: str, full_text: str) -> str:
    """Export as plain text, stripping all markdown formatting."""
    lines = full_text.split("\n")
    result = [title, "=" * len(title), ""]
    for line in lines:
        line = line.strip()
        if line.startswith("#"):
            line = line.lstrip("#").strip()
        if line.startswith("> "):
            line = line[2:]
        if line.startswith("```"):
            continue
        result.append(line)
    return "\n".join(result)


def export_content(title: str, full_text: str, format: str,
                   platform: str = "", topic: str = "", audience: str = "") -> Dict:
    """Main export function. Returns dict with exported_text and metadata."""
    metadata = {
        "title": title,
        "platform": platform,
        "topic": topic,
        "audience": audience,
        "exported_at": datetime.now().isoformat(),
        "format": format,
    }

    exporters = {
        "markdown": export_markdown,
        "zhihu": export_zhihu_draft,
        "x_thread": export_x_thread,
        "xiaohongshu": export_xiaohongshu,
        "plain": export_plain_text,
    }

    exporter = exporters.get(format, export_plain_text)

    if format == "markdown":
        exported = exporter(title, full_text, metadata=metadata)
    else:
        exported = exporter(title, full_text)

    return {
        "exported_text": exported,
        "format": format,
        "char_count": len(exported),
        "metadata": metadata,
    }
