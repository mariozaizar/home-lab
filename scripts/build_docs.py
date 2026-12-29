#!/usr/bin/env python3
"""Zero-dependency static site generator for home-lab/docs.

Reads Markdown guides from guides/*.md and Docker Compose stacks from stacks/*,
and emits static HTML pages in docs/ matching mariozaizar.github.io's design.
"""

from __future__ import annotations

import html
import pathlib
import re
import shutil
from dataclasses import dataclass

ROOT = pathlib.Path(__file__).resolve().parent.parent
GUIDES_DIR = ROOT / "guides"
DOCS_DIR = ROOT / "docs"
DOCS_GUIDES_DIR = DOCS_DIR / "guides"

REPO_URL = "https://github.com/mariozaizar/home-lab"

CATEGORY_ORDER = [
    "Docker",
    "Local AI",
    "Media & Books",
    "Retro Gaming",
    "Networking & VPN",
    "Monitoring",
    "Utilities",
    "Hardware",
    "Linux",
    "Security",
]


@dataclass
class Guide:
    slug: str
    guide_dir: pathlib.Path
    title: str
    category: str
    summary: str
    tags: list[str]
    body_md: str


def parse_frontmatter(text: str, slug: str, guide_dir: pathlib.Path) -> Guide:
    meta: dict[str, str] = {}
    body = text
    if text.startswith("---\n"):
        parts = text.split("\n---\n", 1)
        if len(parts) == 2:
            raw_meta, body = parts[0][4:], parts[1]
            for line in raw_meta.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
    raw_tags = meta.get("tags", "")
    tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
    return Guide(
        slug=slug,
        guide_dir=guide_dir,
        title=meta.get("title", slug),
        category=meta.get("category", "General"),
        summary=meta.get("summary", ""),
        tags=tags,
        body_md=body.strip(),
    )


def slugify_heading(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", text).strip().lower()
    return re.sub(r"[\s-]+", "-", cleaned)


def render_inline(text: str) -> str:
    # Escape HTML first, then restore inline code, links, bold, and italic
    code_tokens: list[str] = []

    def stash_code(match: re.Match[str]) -> str:
        code_tokens.append(f"<code>{html.escape(match.group(1))}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    text = re.sub(r"`([^`]+)`", stash_code, text)
    text = html.escape(text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        r'<a href="\2" rel="noopener noreferrer">\1</a>',
        text,
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)

    for idx, token in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{idx}\x00", token)
    return text


def highlight_env_vars(escaped: str) -> str:
    return re.sub(
        r"(\$\{[^}]+\})",
        r'<span class="tok-var">\1</span>',
        escaped,
    )


def highlight_yaml_value(val: str) -> str:
    if not val:
        return ""
    stripped = val.strip()
    lead = val[: len(val) - len(val.lstrip())]
    trail = val[len(val.rstrip()) :]

    if (stripped.startswith('"') and stripped.endswith('"') and len(stripped) >= 2) or (
        stripped.startswith("'") and stripped.endswith("'") and len(stripped) >= 2
    ):
        inner = highlight_env_vars(html.escape(stripped))
        return f'{html.escape(lead)}<span class="tok-str">{inner}</span>{html.escape(trail)}'

    if stripped.lower() in {"true", "false", "null", "~", "yes", "no"}:
        return f'{html.escape(lead)}<span class="tok-bool">{html.escape(stripped)}</span>{html.escape(trail)}'

    if re.fullmatch(r"-?(?:0o?[0-7]+|\d+(?:\.\d+)?)", stripped):
        return f'{html.escape(lead)}<span class="tok-num">{html.escape(stripped)}</span>{html.escape(trail)}'

    return html.escape(lead) + highlight_env_vars(html.escape(stripped)) + html.escape(trail)


def split_yaml_comment(line: str) -> tuple[str, str]:
    in_single = False
    in_double = False
    for idx, ch in enumerate(line):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx], line[idx:]
    return line, ""


def highlight_yaml(code: str) -> str:
    rendered: list[str] = []
    for line in code.rstrip("\n").splitlines():
        if not line.strip():
            rendered.append("")
            continue
        if line.lstrip().startswith("#"):
            rendered.append(f'<span class="tok-comment">{html.escape(line)}</span>')
            continue

        body, comment = split_yaml_comment(line)
        comment_html = f'<span class="tok-comment">{html.escape(comment)}</span>' if comment else ""

        # Key: value line (including list item with key, e.g. "  - type: bind")
        key_match = re.match(r"^(\s*(?:-\s+)?)([A-Za-z0-9_.-]+)(:)(\s*)(.*)$", body)
        if key_match:
            prefix, key, colon, space, value = key_match.groups()
            prefix_html = re.sub(
                r"(-)", r'<span class="tok-punct">\1</span>', html.escape(prefix), count=1
            )
            rendered.append(
                f'{prefix_html}<span class="tok-key">{html.escape(key)}</span>'
                f'<span class="tok-punct">{colon}</span>{html.escape(space)}'
                f"{highlight_yaml_value(value)}{comment_html}"
            )
            continue

        # Sequence item: "  - value"
        seq_match = re.match(r"^(\s*)(-)(\s+)(.*)$", body)
        if seq_match:
            indent, dash, space, value = seq_match.groups()
            rendered.append(
                f'{html.escape(indent)}<span class="tok-punct">{dash}</span>'
                f"{html.escape(space)}{highlight_yaml_value(value)}{comment_html}"
            )
            continue

        rendered.append(highlight_yaml_value(body) + comment_html)

    return "\n".join(rendered)


def render_code_block(code: str, label: str, href: str | None = None) -> str:
    safe_label = html.escape(label or "text")
    lower_label = (label or "").lower()
    if lower_label in {"yaml", "yml"} or lower_label.endswith((".yaml", ".yml")):
        code_html = highlight_yaml(code)
    else:
        code_html = html.escape(code.rstrip("\n"))
    label_html = (
        f'<a class="code-label code-label-link" href="{html.escape(href)}" rel="noopener noreferrer">{safe_label}</a>'
        if href
        else f'<span class="code-label">{safe_label}</span>'
    )
    return (
        '<div class="code-block">'
        '<div class="code-header">'
        f"{label_html}"
        '<button type="button" class="copy-btn" data-copy-code>Copy</button>'
        "</div>"
        f"<pre><code>{code_html}</code></pre>"
        "</div>"
    )


def markdown_to_html(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]

        if not line.strip():
            i += 1
            continue

        # Fenced code block
        if line.startswith("```"):
            lang = line[3:].strip() or "text"
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            out.append(render_code_block("\n".join(code_lines), lang))
            continue

        # Headings
        heading_match = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading_match:
            level = len(heading_match.group(1))
            text = heading_match.group(2).strip()
            hid = slugify_heading(text)
            out.append(f'<h{level} id="{hid}">{render_inline(text)}</h{level}>')
            i += 1
            continue

        # Blockquote
        if line.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].startswith(">"):
                quote_lines.append(lines[i].lstrip(">").strip())
                i += 1
            out.append(f"<blockquote><p>{render_inline(' '.join(quote_lines))}</p></blockquote>")
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", line):
            items: list[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i]):
                items.append(re.sub(r"^[-*]\s+", "", lines[i]).strip())
                i += 1
            li_html = "".join(f"<li>{render_inline(item)}</li>" for item in items)
            out.append(f"<ul>{li_html}</ul>")
            continue

        # Ordered list
        ol_match = re.match(r"^(\d+)\.\s+", line)
        if ol_match:
            start_num = int(ol_match.group(1))
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i]):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i]).strip())
                i += 1
            li_html = "".join(f"<li>{render_inline(item)}</li>" for item in items)
            start_attr = f' start="{start_num}"' if start_num != 1 else ""
            out.append(f"<ol{start_attr}>{li_html}</ol>")
            continue

        # Paragraph
        para_lines: list[str] = []
        while (
            i < n
            and lines[i].strip()
            and not lines[i].startswith(("```", "#", ">"))
            and not re.match(r"^([-*]|\d+\.)\s+", lines[i])
        ):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def list_recipe_files(guide_dir: pathlib.Path, slug: str) -> list[pathlib.Path]:
    """Return companion files (YAML, configs, scripts) inside a guide's directory in display order."""
    if not guide_dir.is_dir():
        return []
    candidates = [
        p
        for p in guide_dir.iterdir()
        if p.is_file() and not p.name.startswith(".") and p.name != f"{slug}.md"
    ]

    def sort_key(p: pathlib.Path) -> tuple[int, str]:
        name = p.name
        if name == f"{slug}.yaml":
            return (0, name)
        if name.startswith(f"{slug}.") and name.endswith((".yaml", ".yml")):
            return (1, name)
        if name.endswith((".example.yaml", ".example.yml")):
            return (2, name)
        if name.endswith(".sh"):
            return (3, name)
        return (4, name)

    return sorted(candidates, key=sort_key)


def extract_compose_providers(guide_dir: pathlib.Path, slug: str) -> list[str]:
    compose_path = guide_dir / f"{slug}.yaml"
    if not compose_path.is_file():
        return []
    providers: list[str] = []
    seen: set[str] = set()
    for line in compose_path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s*image:\s*['\"]?([^'\"\s#]+)['\"]?", line)
        if not match:
            continue
        image = match.group(1).split("@", 1)[0].split(":", 1)[0]
        parts = image.split("/")
        if len(parts) >= 3:
            provider = parts[1].lower()
        elif len(parts) == 2:
            provider = parts[0].lower()
        else:
            continue
        if provider and provider not in seen:
            seen.add(provider)
            providers.append(provider)
    return providers


def render_recipe_files_section(guide_dir: pathlib.Path, slug: str) -> str:
    files = list_recipe_files(guide_dir, slug)
    if not files:
        return ""

    blocks: list[str] = []
    for path in files:
        content = path.read_text(encoding="utf-8")
        rel_path = path.relative_to(ROOT).as_posix()
        file_url = f"{REPO_URL}/blob/main/{rel_path}"
        blocks.append(render_code_block(content, rel_path, href=file_url))
    return "\n".join(blocks)


def wrap_notes_section(md: str) -> tuple[str, str, str]:
    """Split markdown around '## Notes' so Notes can render inside a blue info callout."""
    match = re.search(r"(?m)^##\s+Notes\s*$", md)
    if not match:
        return md, "", ""
    before = md[: match.start()].rstrip()
    after_heading = md[match.end() :]
    next_heading = re.search(r"(?m)^##\s+", after_heading)
    if next_heading:
        notes_md = after_heading[: next_heading.start()].strip()
        after = after_heading[next_heading.start() :].strip()
    else:
        notes_md = after_heading.strip()
        after = ""
    return before, notes_md, after


def render_guide_rest(md: str) -> str:
    if not md:
        return ""
    before, notes_md, after = wrap_notes_section(md)
    chunks: list[str] = []
    if before:
        chunks.append(markdown_to_html(before))
    if notes_md:
        chunks.append(
            '<aside class="info-callout" aria-label="Notes">'
            '<p class="callout-title"><strong>Notes</strong></p>'
            f"{markdown_to_html(notes_md)}"
            "</aside>"
        )
    if after:
        chunks.append(markdown_to_html(after))
    return "\n".join(chunks)


def page_shell(
    title: str,
    description: str,
    asset_prefix: str,
    main_html: str,
) -> str:
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="color-scheme" content="light dark">
    <script>
      try {{
        const stored = localStorage.getItem('color-scheme');
        if (stored === 'light' || stored === 'dark') {{
          document.querySelector('meta[name="color-scheme"]').content = stored;
        }}
      }} catch (_) {{}}
    </script>
    <title>{html.escape(title)}</title>
    <meta name="description" content="{html.escape(description)}">
    <link rel="icon" type="image/png" href="{asset_prefix}images/light.png">
    <link rel="stylesheet" href="{asset_prefix}styles.css">
    <script src="{asset_prefix}theme.js" defer></script>
  </head>
  <body>
    <header class="site-header">
      <div class="container nav-bar">
        <div class="brand">
          <a class="brand-avatar-link" href="https://www.mariozaizar.com/" aria-label="Mario Zaizar main site" title="mariozaizar.com">
            <img
              class="brand-icon theme-img-light"
              src="{asset_prefix}images/light.png"
              alt="Mario Zaizar"
              width="32"
              height="32"
              decoding="async"
            >
            <img
              class="brand-icon theme-img-dark"
              src="{asset_prefix}images/dark.png"
              alt="Mario Zaizar"
              width="32"
              height="32"
              decoding="async"
            >
          </a>
          <a class="brand-title-link" href="{asset_prefix}index.html">Home Lab</a>
        </div>

        <nav class="nav-actions" aria-label="Primary">
          <a class="nav-sponsor" href="https://github.com/sponsors/mariozaizar">
            <svg class="sponsor-heart" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"></path>
            </svg>
            <span>Sponsor</span>
          </a>

          <div class="nav-icons">
            <button type="button" id="theme-toggle" class="icon-button" title="Toggle color theme">
              <span class="theme-option theme-option-to-dark">
                <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
                </svg>
                <span class="sr-only">Switch to dark theme</span>
              </span>
              <span class="theme-option theme-option-to-light">
                <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <circle cx="12" cy="12" r="4"></circle>
                  <path d="M12 2v2"></path>
                  <path d="M12 20v2"></path>
                  <path d="m4.93 4.93 1.41 1.41"></path>
                  <path d="m17.66 17.66 1.41 1.41"></path>
                  <path d="M2 12h2"></path>
                  <path d="M20 12h2"></path>
                  <path d="m6.34 17.66-1.41 1.41"></path>
                  <path d="m19.07 4.93-1.41 1.41"></path>
                </svg>
                <span class="sr-only">Switch to light theme</span>
              </span>
            </button>
          </div>
        </nav>
      </div>
    </header>

    <main>
{main_html}
    </main>

    <footer class="site-footer">
      <div class="container footer-bar">
        <p style="margin: 0;">&copy; 2026 <a href="https://www.mariozaizar.com/">Mario Zaizar</a></p>
        <div class="footer-links">
          <a class="icon-button" href="{REPO_URL}" aria-label="GitHub repository" title="View on GitHub">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <path d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2z"></path>
            </svg>
          </a>
        </div>
      </div>
    </footer>
  </body>
</html>
"""


def build() -> None:
    guides: list[Guide] = []
    for path in sorted(GUIDES_DIR.glob("*/*.md")):
        if path.stem != path.parent.name:
            continue
        guides.append(
            parse_frontmatter(path.read_text(encoding="utf-8"), path.stem, path.parent)
        )

    grouped: dict[str, list[Guide]] = {}
    for g in guides:
        grouped.setdefault(g.category, []).append(g)

    ordered_categories = [c for c in CATEGORY_ORDER if c in grouped] + [
        c for c in sorted(grouped) if c not in CATEGORY_ORDER
    ]

    def effective_tags(g: Guide) -> list[str]:
        cat_tag = g.category.lower()
        seen = {cat_tag}
        tags = [cat_tag]
        extra = list(g.tags)
        extra.extend(extract_compose_providers(g.guide_dir, g.slug))
        for t in extra:
            key = t.lower()
            if key not in seen:
                seen.add(key)
                tags.append(t)
        return tags

    # Remove stale guide directories before rebuilding
    if DOCS_GUIDES_DIR.exists():
        shutil.rmtree(DOCS_GUIDES_DIR)

    # Build individual guide pages
    for g in guides:
        out_dir = DOCS_GUIDES_DIR / g.slug
        out_dir.mkdir(parents=True, exist_ok=True)

        parts = re.split(r"(?m)^(?=##\s+)", g.body_md, maxsplit=1)
        intro_html = markdown_to_html(parts[0].strip())
        rest_html = render_guide_rest(parts[1].strip()) if len(parts) > 1 else ""
        files_html = render_recipe_files_section(g.guide_dir, g.slug)
        content_html = "\n".join(
            chunk for chunk in (intro_html, files_html, rest_html) if chunk
        )

        all_tags = effective_tags(g)
        tag_pills = "".join(
            f'<span class="card-badge{" card-badge-wip" if tag.lower() == "wip" else ""}">{html.escape(tag)}</span>'
            for tag in all_tags
        )
        tags_footer = (
            f'<div class="guide-tags" aria-label="Tags">{tag_pills}</div>' if tag_pills else ""
        )
        main_html = f"""      <div class="container guide-main">
        <article class="guide-layout prose">
          <aside class="warning-callout warning-callout-top" aria-label="Disclaimer">
            <strong>Disclaimer:</strong> Guides and configurations are provided as-is for educational and personal home lab use. Review settings before deploying, secure your own credentials, and only run security tools on networks and devices you own or have permission to test.
          </aside>
          {content_html}
          {tags_footer}
        </article>
      </div>"""

        page = page_shell(
            title=f"{g.title} | Home Lab - Guides",
            description=g.summary,
            asset_prefix="../../",
            main_html=main_html,
        )
        (out_dir / "index.html").write_text(page, encoding="utf-8")

    # Build index page
    sections_html: list[str] = []

    for cat in ordered_categories:
        cat_guides = sorted(grouped[cat], key=lambda item: item.title.lower())
        cat_id = slugify_heading(cat)

        rows_html: list[str] = []
        for g in cat_guides:
            all_tags = effective_tags(g)
            tags_str = " ".join(all_tags)
            search_blob = f"{g.title} {g.category} {g.summary} {tags_str} {g.slug}"
            tag_pills = "".join(
                f'<span class="card-badge{" card-badge-wip" if tag.lower() == "wip" else ""}">{html.escape(tag)}</span>'
                for tag in all_tags
            )
            rows_html.append(
                f'<tr class="guide-row" data-search="{html.escape(search_blob)}">'
                f'<th scope="row" class="col-name">'
                f'<a class="table-guide-link" href="guides/{html.escape(g.slug)}/index.html">'
                f'{html.escape(g.title)} <span class="row-arrow" aria-hidden="true">&nearr;</span></a></th>'
                f'<td class="col-desc">{html.escape(g.summary)}</td>'
                f'<td class="col-tags"><div class="tag-list">{tag_pills}</div></td>'
                "</tr>"
            )

        sections_html.append(
            f'<section class="category-section" data-category-section="{cat_id}" aria-labelledby="cat-{cat_id}">'
            f'<h2 id="cat-{cat_id}" class="category-heading">{html.escape(cat)}</h2>'
            '<div class="table-scroll" tabindex="0" role="region" '
            f'aria-label="{html.escape(cat)} guides">'
            '<table class="guides-table">'
            '<thead><tr><th scope="col">Guide</th><th scope="col">Description</th><th scope="col">Tags</th></tr></thead>'
            f'<tbody>{"".join(rows_html)}</tbody>'
            "</table>"
            "</div>"
            "</section>"
        )

    index_main = f"""      <section class="hero" aria-labelledby="hero-title">
        <div class="container">
          <h1 id="hero-title" class="hero-title">
            <span class="accent-text">Home Lab</span> Guides
          </h1>
          <p class="hero-lead">
            Practical, copy-and-paste Docker Compose files, setup notes, and hardware recipes organized in one place, so spinning up a service takes minutes instead of hours.
          </p>
          <div class="hero-search">
            <label for="guide-search" class="sr-only">Search guides</label>
            <svg class="hero-search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <circle cx="11" cy="11" r="8"></circle>
              <path d="m21 21-4.3-4.3"></path>
            </svg>
            <input
              type="search"
              id="guide-search"
              class="search-input"
              placeholder="Search by guide, service, category, or tag"
              autocomplete="off"
            >
          </div>
        </div>
      </section>

      <section id="catalog" class="catalog" aria-label="Guides catalog">
        <div class="container">
          {"".join(sections_html)}

          <div id="catalog-empty" class="empty-state" hidden>
            No guides matched your filter. Try clearing the search box or choosing another category.
          </div>

          <aside class="warning-callout" aria-label="Disclaimer">
            <strong>Disclaimer:</strong> Guides and configurations are provided as-is for educational and personal home lab use. Review settings before deploying, secure your own credentials, and only run security tools on networks and devices you own or have permission to test.
          </aside>
        </div>
      </section>"""

    index_page = page_shell(
        title="Home Lab - Guides",
        description="Self-hosted Docker Compose recipes, Linux server notes, and SBC hardware guides.",
        asset_prefix="",
        main_html=index_main,
    )
    (DOCS_DIR / "index.html").write_text(index_page, encoding="utf-8")
    print(f"Built {len(guides)} guide pages and docs/index.html")


if __name__ == "__main__":
    build()
