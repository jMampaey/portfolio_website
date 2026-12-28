"""Scaffold a new blog post: create the page from the template and list it on blog.html.

Usage (from the repo root):
    python tools/new_blog_post.py "Post Title" --summary "One sentence hook." --tags "C++,Animation"

Add --folder nox to put the post in a subfolder (blog/nox/<slug>.html) together with
other posts about the same project. Its images then go in images/blog/nox/<slug>/.

What it does:
  1. Creates blog/<slug>.html from tools/blog_post_template.html, with the title,
     date, tags, summary and read-time estimate filled in.
  2. Creates an empty source-assets/images/blog/<slug>/ folder to drop your
     images into.
  3. Adds a matching <div class="blog-card"> entry to blog.html, right before
     the "<!-- /BLOG CARDS -->" marker, so the post is listed immediately.

It does NOT touch index.html - the homepage only features 1-2 posts, so add or
swap the featured card there by hand (copy the same block between the
"BLOG CARDS" markers in index.html).

After running this, you still need to:
  - Write the actual post content in blog/<slug>.html (see the comments in
    tools/blog_post_template.html for the available content blocks).
  - Drop a hero/thumbnail image (and any inline images) into
    source-assets/images/blog/<slug>/, referenced as plain .png/.jpg in the HTML.
  - Run `python tools/optimize_images.py` to generate the .webp copies and
    rewrite the <img> tags.
"""

import argparse
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "tools" / "blog_post_template.html"
BLOG_INDEX = ROOT / "blog.html"


def slugify(title):
    slug = title.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def format_date(d):
    return f"{d.day} {d.strftime('%B')} {d.year}"


ORIGINAL_TAGS_BLOCK = """<div class="project-tags">
                    <div class="project-tag">{{TAG_1}}</div>
                    <div class="project-tag">{{TAG_2}}</div>
                    <div class="project-tag">{{TAG_3}}</div>
                </div>"""


def build_tags_block(tags):
    # Up to 3 tag pills; drop unused placeholders instead of leaving them empty.
    pills = "\n".join(f'                    <div class="project-tag">{t}</div>' for t in tags)
    return f'<div class="project-tags">\n{pills}\n                </div>'


def build_card_tags_html(tags):
    parts = []
    for i, t in enumerate(tags):
        if i > 0:
            parts.append('<img src="assets/images/icons/tag-line.svg" alt="" class="tag-divider">')
        parts.append(f'<span class="blog-tag">{t}</span>')
    return "\n                            ".join(parts)


def main():
    parser = argparse.ArgumentParser(description="Scaffold a new blog post.")
    parser.add_argument("title", help="Post title, e.g. \"Root Motion Extraction\"")
    parser.add_argument("--slug", help="URL slug; derived from the title if omitted")
    parser.add_argument("--folder", default="",
                         help="Subfolder of blog/ for related posts, e.g. \"nox\"; omit for none")
    parser.add_argument("--summary", default="One-sentence hook for this post.",
                         help="Short hook used in the card description and meta description")
    parser.add_argument("--tags", default="C++",
                         help="Comma-separated tags, 1-3, e.g. \"C++,Animation,Architecture\"")
    parser.add_argument("--date", default=None, help="Publish date as 'D Month YYYY'; defaults to today")
    parser.add_argument("--read-time", type=int, default=5, help="Estimated read time in minutes")
    args = parser.parse_args()

    slug = args.slug or slugify(args.title)
    folder = slugify(args.folder)
    post_ref = f"{folder}/{slug}" if folder else slug  # path below blog/ and images/blog/
    post_path = ROOT / "blog" / f"{post_ref}.html"
    image_dir = ROOT / "source-assets" / "images" / "blog" / post_ref

    if post_path.exists():
        raise SystemExit(f"{post_path} already exists - pick a different title or pass --slug.")

    tags = [t.strip() for t in args.tags.split(",") if t.strip()][:3]
    if not tags:
        tags = ["C++"]
    publish_date = args.date or format_date(date.today())

    template = TEMPLATE.read_text(encoding="utf-8")

    if ORIGINAL_TAGS_BLOCK not in template:
        raise SystemExit("blog_post_template.html's tags block has changed - update new_blog_post.py to match.")
    template = template.replace(ORIGINAL_TAGS_BLOCK, build_tags_block(tags), 1)

    replacements = {
        "{{TITLE}}": args.title,
        "{{SLUG}}": post_ref,
        "{{DATE}}": publish_date,
        "{{READ_TIME}}": str(args.read_time),
        "{{SUMMARY}}": args.summary,
    }
    if folder:
        # One level deeper, so relative links need an extra "../".
        template = template.replace('"../', '"../../')
    for placeholder, value in replacements.items():
        template = template.replace(placeholder, value)

    post_path.parent.mkdir(parents=True, exist_ok=True)
    post_path.write_text(template, encoding="utf-8", newline="\n")
    image_dir.mkdir(parents=True, exist_ok=True)

    # Add a matching card to blog.html, just before the "/BLOG CARDS" marker.
    blog_html = BLOG_INDEX.read_text(encoding="utf-8")
    card = f"""
                <div class="blog-card">
                    <div class="blog-card-thumbnail">
                        <img src="assets/images/blog/{post_ref}/hero.png" alt="{args.title} thumbnail">
                    </div>
                    <div class="blog-card-body">
                        <span class="blog-card-meta">{publish_date} &middot; ~{args.read_time} min read</span>
                        <h3 class="blog-card-title">{args.title}</h3>
                        <div class="blog-card-tags">
                            {build_card_tags_html(tags)}
                        </div>
                        <p class="blog-card-description">{args.summary}</p>
                        <a href="blog/{post_ref}.html" class="blog-select-btn">
                            Select
                        </a>
                    </div>
                </div>
"""
    marker = "                <!-- /BLOG CARDS -->"
    if marker not in blog_html:
        raise SystemExit("Could not find the '<!-- /BLOG CARDS -->' marker in blog.html - add the card by hand.")
    blog_html = blog_html.replace(marker, card + marker)
    BLOG_INDEX.write_text(blog_html, encoding="utf-8", newline="\n")

    print(f"Created {post_path.relative_to(ROOT).as_posix()}")
    print(f"Created {image_dir.relative_to(ROOT).as_posix()}/ (drop hero.png and any inline images here)")
    print(f"Added a card for it to {BLOG_INDEX.name}")
    print()
    print("Next steps:")
    print(f"  1. Write the post content in blog/{post_ref}.html")
    print(f"  2. Add images to source-assets/images/blog/{post_ref}/ (hero.png at minimum)")
    print("  3. Run: python tools/optimize_images.py")
    print("  4. Optionally feature it on the homepage: copy its <div class=\"blog-card\"> block")
    print("     from blog.html into the BLOG CARDS section of index.html")


if __name__ == "__main__":
    main()
