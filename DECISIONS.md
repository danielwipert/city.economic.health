# Decision log

Decisions made through logic gates (see `CLAUDE.md`). Newest first.

| Date | Decision | Why | Where it lives |
|------|----------|-----|----------------|
| 2026-12-05 | Grade labels describe rank, not conditions: A+ Leading, A Strong, A- Solid, B+ Well ahead, B Ahead, B- Slightly ahead, C+ Middle of the pack, C Slightly behind, C- Behind the pack, D Weakest. Alarm emojis removed. Homepage stat "Average or Better" renamed "Clearly Ahead" (still counts B or higher). Letters and cutoffs unchanged | Scores are ranks among 50 metros, so words like "Critical" and "Emergency" overclaimed (e.g. New York at 4.5% unemployment shown as "Critical") and hurt credibility. "Middle of the pack" sits on C+ because the typical metro scores about 48 | `calculate_metrics_reconciled_V6.py` (`GRADE_SCALE`), `generate_site.py` and `generate_pdf_report.py` (`GRADE_DESCRIPTIONS`), README tables |
| 2026-12-05 | SEO round 1: technical basics (descriptions, canonical URLs, share-preview tags and image, structured data, sitemap, robots.txt, Search Console) plus search-friendly wording (city titles like "Chicago Economy: Jobs, Wages & Housing Grade (Nov 2026)", visible "Updated" date, "Metros with similar scores" links, byline linking to danielwipert.com). New page types (comparisons, weekly "what changed") left for round 2 | The 50 city pages are the best content; this helps them rank without a big build | `seo.py`, `generate_site.py`, `city_page.py`, `site_assets/og-image.png` |
| 2026-12-05 | Homepage link: keep the existing Weekly Trackers card on danielwipert.com and point it at the new address | Smallest change; links from the main site help the subdomain | `homepage` repo, `src/content/projects/metro-economic-health.md` |
| 2026-12-05 | Move the site to `metros.danielwipert.com` (still hosted on GitHub Pages) | Matches the report's name; short | `seo.py` (`SITE_URL`), `docs/CNAME`, DNS record in Cloudflare |
| 2026-11-18 | Go live with the middle-ground wording (~300 words, two sentences per metric: what, then so what); Days on Market wording nit left for later | Clear and accurate at half the length; all checks pass | `city_econ_pipeline.py` |
| 2026-11-18 | After the short test overshot (179 words, too thin), aim for a middle ground | Short version dropped key numbers and the practical meaning | `city_econ_pipeline.py` |
| 2026-11-18 | Tighten write-ups with writing rules on the same AI model first | No extra cost; try before switching models | `city_econ_pipeline.py` |
| 2026-11-18 | Homepage, rankings and methodology get the editorial look and plain-English copy; go live now. Methodology text rewrite left as a possible later job | Whole site matches the new city pages | `site_style.py`, `generate_site.py` |
| 2026-11-18 | Redesign the remaining three pages together, in one preview | One review round for a consistent site | — |
| 2026-11-18 | Favicon: rising bar chart on deep teal | Reads as "data and growth" and stays clear at 16px | `site_assets/`, linked from `page_shell` in `generate_site.py` |
| 2026-11-18 | Put the redesigned city page live for all 50 cities; other pages follow next | Preview approved; fixes the dated look where readers land most | `city_page.py`, `docs/assets/city.css` |
| 2026-11-18 | City page layout: one section per metric (explanation, headline number, score bar, write-up together) | Each metric used to appear in three disconnected places | `city_page.py` |
| 2026-11-18 | Look and feel: clean and editorial (serif headings, calm colors, white space) | Matches the plain, careful tone of the write-ups | `city_page.py` (`CITY_CSS`) |
| 2026-11-18 | New plain-English write-ups go live now; tighten wording later with the redesign | Fixes wrong Cost of Living / Days on Market text on the live site today | `city_econ_pipeline.py` |
| 2026-11-17 | Spell out each metric's verdict ("a strength: more affordable than most") in the AI's data | The AI kept reading Cost of Living backwards when left to work out the direction | `city_econ_pipeline.py` (`VERDICT_WORDS`) |
| 2026-11-17 | Test new write-ups on the working branch before going live | See the result before the public does | GitHub Actions runs #61, #62 |
| 2026-11-17 | Metric explanation wording approved as drafted | Short, plain, matches how scores are calculated | `generate_site.py` (`METRIC_EXPLAINERS`) |
| 2026-11-17 | Show one plain sentence under each metric name, always visible | Nobody has to click to understand a metric | `generate_site.py` |
| 2026-11-17 | Fix the write-ups before the redesign | Wrong Days on Market text was live | `city_econ_pipeline.py` |
| 2026-11-11 | Run the city briefs through OpenRouter (`meta-llama/llama-3.3-70b-instruct`) instead of Together AI | Together AI dropped the model from its pay-per-use plan, and every run after Oct 19 failed | `city_econ_pipeline.py`, `OPENROUTER_API_KEY` secret |
