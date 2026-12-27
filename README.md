# portfolio_website
A website about myself and my game development experience

## Writing a new blog post

```
python tools/new_blog_post.py "Post Title" --summary "One sentence hook." --tags "C++,Animation"
```

This creates `blog/<slug>.html` from `tools/blog_post_template.html`, an empty
`source-assets/images/blog/<slug>/` folder for your images, and a matching
card on `blog.html`. Then:

1. Write the post content in `blog/<slug>.html` - the template has comments
   showing which section types (text+code, text+image, inline diagram, etc.)
   are available to copy/paste.
2. Drop a hero/thumbnail image (and any inline images) into
   `source-assets/images/blog/<slug>/`, referenced as plain `.png`/`.jpg`.
3. Run `python tools/optimize_images.py` to generate the `.webp` copies and
   rewrite the `<img>` tags automatically.
4. Optionally feature the post on the homepage by copying its `.blog-card`
   block from `blog.html` into the `BLOG CARDS` section of `index.html`
   (keep it to the latest 1-2 posts there).

See `tools/optimize_images.py` and `tools/optimize_videos.py` for the same
workflow applied to project pages.
