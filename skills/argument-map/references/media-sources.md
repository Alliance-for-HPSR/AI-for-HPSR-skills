# Media and social sources for argument maps

How to find what is being said in a country's media and online — prioritised by
how free and defensible each layer is. Use this when the user wants the map
grounded in *public discourse*, not only in position papers and literature.

## Layer 1 — country online news (prioritise this)

**GDELT DOC 2.0** (`scripts/media_search.py gdelt`) monitors online news
worldwide in 100+ languages, free, no key. Filter by `sourcecountry:` (FIPS
2-letter code: KE Kenya, SF South Africa, NI Nigeria, IN India, BR Brazil, SZ
Switzerland, UK United Kingdom…) and `sourcelang:`. Run 2–4 query variants per
debate (the policy term, its local phrasing, key actors' names). Then **read
the promising articles** with WebFetch — GDELT gives you the URLs; the
arguments are in the articles. If the API rate-limits from a shared cloud IP,
the script prints the query URL — retry it with WebFetch, or run locally.

**Media Cloud** (mediacloud.org) — free account; curated *national media
collections* (e.g. "Kenya — national") that answer "which outlets matter in
this country" better than GDELT's firehose. Use it to identify the top outlets,
then search/read them directly (site: web searches on those domains works well).

**Complement, don't replace:** targeted web search on the country's major
outlets by name remains the highest-precision tool once you know which outlets
matter.

Whatever the route, record which outlets/countries/languages were covered in
the methods note — media grounding is only as honest as its declared coverage.

## Layer 2 — social media that is actually open

**Bluesky** (`scripts/media_search.py bluesky`) — genuinely free public search
API. Useful for elite/policy/journalist discourse in some countries; near-empty
in many others. Always check volume before treating it as signal, and say in
the methods note that Bluesky skews Western, urban, and tech/policy-adjacent.

**Reddit** — free API tier is fine for reading topical subreddits; country
subreddits can carry real debate. Same representativeness caveat.

**X/Twitter** — no free read access worth having (paid tiers from ~$200/month,
still thin). Don't scrape; if the user needs X, that's a budget conversation.

## Layer 3 — TikTok, Reels, YouTube Shorts (the honest answer)

There is **no free open API** for what's being said on TikTok or Instagram
Reels. The legitimate routes:

- **TikTok Research API** — free but application-gated (academic and
  non-profit researchers; EU-based researchers also have a DSA Article 40
  route). A WHO-hosted programme plausibly qualifies — worth an institutional
  application if video discourse matters to the work.
- **Meta Content Library** (CrowdTangle's successor) — same story: free,
  application-gated researcher access covering public Facebook/Instagram
  content.
- Even with access, short video is speech + visuals: analysis means pulling
  transcripts/captions, which these APIs only partially provide.

Without approved access, the defensible fallbacks are: (a) manual qualitative
review — watch the top results for the debate's hashtags and treat it as
fieldnotes, cited as such; (b) news coverage *about* the TikTok discourse;
(c) commercial social-listening platforms (enterprise-priced). Never scrape
these platforms, and never present platform-wide claims from a handful of
manually viewed videos.

## How media sources feed the map

Media articles and posts mostly serve as **evidence that an argument is being
made and by whom** (the `holders` field and node sources) — they rarely settle
empirical claims (that's the literature's job). A quote from a health minister
in a national daily is a first-class source for a node; a viral post is
evidence of salience, not of validity. Grade accordingly in the `evidence`
field, and prefer linking the underlying document when a post points to one.
