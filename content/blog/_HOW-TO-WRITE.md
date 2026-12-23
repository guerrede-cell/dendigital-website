# Writing a post

1. Take the top NEXT row in `_PLAN.md`. Never write two posts for the same main search.
2. Create `content/blog/your-page-address.md`. Copy the block at the top of an existing post: title, description (165 characters or less), date, keyword, answer, image, alt.
3. Rules
   - Answer the question first. Plain words, short paragraphs, 600 to 1,000 words.
   - Use only true facts. No invented prices, clients, quotes, reviews or numbers. If a fact is needed from Dennis, leave it out of the post and ask him in the daily report.
   - Check anything about how Google or another platform works against its own help pages, and link to them.
   - Use at least one real job, photo or result when there is one. Client results need to be ones already public on the site, or approved.
   - No copied town pages. See "Town posts" in `_PLAN.md`.
   - Search terms: the post's main search goes in the title or `seo_title`, the description, the short answer or first paragraph, and one heading, in natural wording. Use related phrases people search too. Never repeat a phrase just to repeat it.
   - Local: every post names two to four of the target towns or counties where they make the advice concrete (an example job, a sample search, a service area), and rotates which ones. Say "New Jersey" or "NJ" in the title or description when the search includes it. No lists of towns stuffed into a paragraph, and no invented jobs or clients in a town.
   - AI answers: open with a two or three sentence answer that makes sense by itself, name DenDigital and what it does once near the end, and keep each common question's answer complete on its own.
   - Prices: the only approved figure is "projects start at about $499", and the final price depends on design, pages, custom features and SEO. Do not add other prices.
   - Spanish posts: add `lang: es` at the top, write naturally for Spanish speakers in New Jersey (use tú), and title the FAQ `## Preguntas comunes`. Link to /es and one other post.
   - Cover picture: made for every post, always different. Write `content/covers/<post-address>.html` (the inside of a 1200x675 stage) and run `python3 tools/make_cover.py <post-address>`. The idea comes from the title: one clear picture that shows the point (a receipt for cost, a map with a missing pin for "can't find you"), plus 2 to 6 large words. Navy, gold, off-white, sand and small touches of red. Change the background, layout and object each time, and compare with the covers on /blog. Mark every text block with `data-in` so the script can warn when text runs off. Set `image: /images/blog/<post-address>.jpg` and describe the picture in `alt`. If a photo in the Drive folder "Dendigital blog covers" is a better match, use it inside the design. The build stops if two posts share a cover.
   - Link to one service page and one other post. End with `## Common questions` and `### ` questions. They become the FAQ and its schema.
4. Run `python3 tools/build_blog.py`. It rebuilds the post, blog page, sitemap and feed. A future date stays hidden until the script runs on or after that day.
5. Mark the row DONE and open a pull request. Dennis has asked for daily posts to be merged automatically once every check passes. Hold the post for him if a check fails, a fact can't be confirmed, or anything outside the blog would change.
6. If every remaining topic would repeat a post that is already here, do not write a new one. Improve the weakest existing post instead and set its `updated:` date.
