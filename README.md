# solutions-explore

A searchable, filterable **Explore** catalog of Acclero Technologies solutions and blog posts, published with GitHub Pages.

- `index.html`: the Explore page. It loads `data/catalog.json` and lets visitors search, filter by industry, offering and solution type, and switch between Solutions and Blog. Filters are kept in the URL, so a filtered view can be shared as a link.
- `content/solutions/<slug>.md`: one file per solution (the source of truth).
- `content/blog/<slug>.md`: one file per blog post (the source of truth).
- `data/offerings.json`: the 12 Acclero offerings used to group everything.
- `data/catalog.json`: generated from the files above. Don't edit it by hand.
- `scripts/build_catalog.py`: rebuilds and validates `data/catalog.json` (Python 3.9+, no extra packages).

Sources: [solutions](https://www.acclerotech.com/solutions), [blog](https://www.acclerotech.com/blog) and the [home page](https://www.acclerotech.com/) for the offerings.

## Add a new solution

1. Create `content/solutions/<slug>.md`. Use lowercase words joined by hyphens for the slug; it must be unique.
2. Fill in the front matter (wrap values in double quotes):

   ```markdown
   ---
   title: "Claims Triage Guidance Agent – AI-Driven Claims Cycle Time Reduction"
   slug: "claims-triage-guidance-agent-ai-driven-claims-cycle-time-reduction"
   type: "Guidance Agent"
   kpi: "Claims Cycle Time Reduction"
   summary: "One sentence, in your own words, on what the solution does."
   industry: "Insurance"
   offering: "Industry Workflow Optimization"
   source_url: "https://www.acclerotech.com/solutions/..."
   ---

   The same summary, or a longer description.

   [Read the full solution on acclerotech.com](https://www.acclerotech.com/solutions/...)
   ```

3. Rebuild the catalog: `python3 scripts/build_catalog.py`
4. Commit the new `.md` file **and** the updated `data/catalog.json`, then open a pull request.

Field notes:

| Field | Required | Notes |
|---|---|---|
| `title` | yes | As shown on acclerotech.com. |
| `type` | no | One of `Guidance Agent`, `Copilot Agent`, `Industry Solution`, `Integration`, `How-to & Accelerator`. A new value simply becomes a new filter option. |
| `kpi` | no | The metric the solution moves. For Guidance Agents it's the text after "AI-Driven" in the title. Leave `""` if the page names none. |
| `summary` | yes | One short sentence in your own words. Don't paste copy from the website. |
| `industry` | yes | Reuse an existing value where possible (e.g. `Utilities`, `Insurance`, `Cross-industry`) so the filter stays tidy. |
| `offering` | yes | Must exactly match a `name` in `data/offerings.json`. The build fails otherwise. |
| `source_url` | yes | The solution's page on acclerotech.com. |

## Add a new blog post

1. Create `content/blog/<slug>.md`. Use the slug from the post's URL (`https://www.acclerotech.com/post/<slug>`).
2. Fill in the front matter:

   ```markdown
   ---
   title: "Post title as published"
   slug: "post-slug-from-the-url"
   date: "2026-12-01"
   summary: "One sentence, in your own words, on what the post argues."
   offering: "AI Optimization"
   source_url: "https://www.acclerotech.com/post/post-slug-from-the-url"
   ---

   The same summary.

   [Read the full post on acclerotech.com](https://www.acclerotech.com/post/post-slug-from-the-url)
   ```

3. `date` must be `YYYY-MM-DD`. Posts are listed newest first.
4. Run `python3 scripts/build_catalog.py`, commit the `.md` file and `data/catalog.json`, and open a pull request.

## Check before you commit

```bash
python3 scripts/build_catalog.py          # rebuild
python3 scripts/build_catalog.py --check  # fails if catalog.json is stale
```

The build stops with a clear message if a required field is missing, an offering name is misspelt, a date is malformed, or two items share a slug.

## Preview locally

The page loads `data/catalog.json` with `fetch`, which browsers block for files opened straight from disk. Serve the folder instead:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Publish with GitHub Pages

After the first pull request is merged: repo **Settings → Pages → Build and deployment → Deploy from a branch**, choose `main` and `/ (root)`, then save. The site appears at `https://acclerotechnologies.github.io/solutions-explore/` within a minute or two. The `.nojekyll` file tells Pages to serve the files as they are.

## How the initial catalog was built

The first 200 solutions and 20 posts were taken from the acclerotech.com listing pages in December 2026. Summaries were written fresh, not copied. Three things were inferred, so check them when you edit an entry:

- **Industry** comes from the industry section a card sits in on the solutions page. Items that apply anywhere are `Cross-industry`.
- **Offering** was assigned by rule. Guidance Agents default to Industry Workflow. Compliance, audit, privacy, permit and fraud agents go to Security & Compliance. Copilot productivity agents go to Business Workflow. Integrations, dashboards, Copilot Studio how-tos and sidecar migrations go to their matching offerings.
- **Blog dates**: the blog listing shows only month and day, so the year was set to 2026 (every listed post is from the past 12 months).
