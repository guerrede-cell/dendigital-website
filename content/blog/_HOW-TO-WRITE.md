# Writing a post

1. Take the top NEXT row in `_PLAN.md`. Never write two posts for the same main search.
2. Create `content/blog/your-page-address.md`. Copy the block at the top of an existing post: title, description (165 characters or less), date, keyword, answer, image, alt.
3. Rules
   - Answer the question first. Plain words, short paragraphs, 600 to 1,000 words.
   - Use only true facts. No invented prices, clients, quotes, reviews or numbers. If a fact is needed from Dennis, ask for it in the pull request.
   - Check anything about how Google or another platform works against its own help pages, and link to them.
   - Use at least one real job, photo or result when there is one. Client results need to be ones already public on the site, or approved.
   - No copied town pages.
   - Link to one service page and one other post. End with `## Common questions` and `### ` questions. They become the FAQ and its schema.
4. Run `python3 tools/build_blog.py`. It rebuilds the post, blog page, sitemap and feed. A future date stays hidden until the script runs on or after that day.
5. Mark the row DONE, open a pull request, and let Dennis read it before it goes live.
