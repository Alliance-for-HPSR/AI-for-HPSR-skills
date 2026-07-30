# Retrieval backends (shared with hpsr-rapid-review)

Europe PMC is always on; the rest are recommended by topic at scope.

| Source | Script | Use for | Access |
|---|---|---|---|
| Europe PMC | `epmc.py` | Biomedical core (contains all of PubMed) + OA full text | Keyless |
| OpenAlex | `openalex.py` | Broad, non-MEDLINE: policy, development, social science | Keyless (~100 searches/day); free key raises it |
| Epistemonikos | `epistemonikos.py` | Systematic reviews and syntheses | Free token (`EPISTEMONIKOS_API_TOKEN`), browser fallback |
| arXiv | `arxiv.py` | AI/ML/computational **preprints** | Keyless |
| Global Index Medicus | `gim.py` | LMIC/regional (LILACS, AIM, IMEMR, IMSEAR, WPRIM) | Browser (Claude-in-Chrome); see `gim.md` |
| Grey literature | `greylit.py` | Institutional/policy reports | Web search + browser; see `grey-literature.md` |
| Google Scholar | `scholar.py` | Highest-yield browser channel for grey-heavy/entity-scoped topics | **Off by default, opt-in, user-owned**; user solves any CAPTCHA |
| Snowballing | `snowball.py` | References + citing works from the selected set | Keyless OpenAlex |
| MeSH | `mesh_lookup.py` | Term expansion | Keyless |

**Keys are never pasted into chat** — the user sets them as environment variables
in their own shell. Preprints (arXiv, and medRxiv/bioRxiv via Europe PMC and
OpenAlex) are flagged `is_preprint` and annotated as not peer-reviewed. Retracted
records are flagged `is_retracted` and excluded.

**Access and terms.** APIs are used as intended, within their rate limits.
Bot-shielded open-access repositories (WHO IRIS, GIM) are read in the user's own
browser for specific documents — legitimate retrieval, never bulk scraping, and
never solving a CAPTCHA. Google Scholar has no API and its terms prohibit
automated querying, so it is opt-in and user-owned, at low volume, with the user
solving any CAPTCHA — the same posture as Publish or Perish.
