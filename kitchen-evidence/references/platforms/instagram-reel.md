# Platform profile: Instagram reel

Loaded by `kitchen-evidence` (scan, mine, teardown, results) and read by
`kitchen-hooks` through the evidence it writes. Same eight headings as every
profile.

## Intent

Feed. Nobody searched for this reel; it has to earn a stop mid-scroll. So a
reel opens on tension first - a question, a vivid specific, a twist or a
claimed payoff (the catch mechanisms in the writing floor) - and delivers
the answer after the stop.

## Hook surface

The hook is all four together, and they must agree with each other:

1. The spoken first line.
2. The on-screen text.
3. The first frame (and the cover in the grid).
4. The caption's first line, for sound-off scrollers.

## Ranking metric

The machine copy is the `instagram-reel` metric rule in `../vocabulary.json`,
which mirrors the hierarchy in
`../../../kitchen-hooks/references/performance-and-trends.md`:

1. Shares plus saves plus follows, summed (whichever of the three are
   present). Measured.
2. Else plays, views or reach, the first present. Plays and views are Public
   when scraped; reach is Measured.
3. Else likes. Public, and the weakest proxy; say so.

Rank against the account's own median, never against other accounts.
Recency-adjust: a 3-day-old reel at the median is outperforming.

## Specs

| Spec | Value | Source | Checked |
|---|---|---|---|
| Aspect ratio | Accepted from 1.91:1 to 9:16. Shoot and cut at 9:16. | Instagram Help Center, "Reels Resolution and Size" (help.instagram.com/1038071743007909), read as a search-result excerpt; the page was not opened. | 2026-11-29 |
| Resolution | At least 720 px and 30 frames a second (Meta). 1080 x 1920 is the common recommendation. | Minimum: as above. 1080 x 1920: third-party guides (for example Hootsuite), not confirmed on a Meta page. | 2026-11-29 |
| On-screen text | 8 words at most, never a copy of the spoken line. | House rule: `../../../kitchen-hooks/references/hook-writing-floor.md`, "Sentence craft". | 2026-11-29 |
| The hook window | The first one to three seconds. | House rule: `kitchen-hooks` shoot and analyze modes. | 2026-11-29 |
| Hashtags | Five at most, each one specific to the dish or the audience. | Instagram's help page on tagging, as reported by a review on 2026-12-13 ("up to 5 tags"); the page would not open again when re-checked, so confirm in the app. | 2026-12-13 |
| Caption search phrase | The dish's plain name, as a parent would search it, appears once in the caption. | Instagram, "Breaking down how Instagram search works" (about.instagram.com/blog/announcements/break-down-how-instagram-search-works), as reported by the same review. | 2026-12-13 |

## Lead time

None set. Reels are a feed surface and post in the season they serve; the
seasonality calendar in `../../../kitchen-hooks/references/performance-and-trends.md`
says which season that is. No platform figure for a reel lead time was
found or checked (2026-11-29), so none is stated.

## Source ladder

The existing ladder in `../../../kitchen-hooks/references/instagram-data.md`
applies unchanged, with a connected source on top:

| Rung | Source | Grade |
|---|---|---|
| 0 | Any connected Instagram analytics source on Ali's account (a connector or token the session has). The skills name no single vendor. | Measured |
| 1 | Instagram Graph API with the token in `~/.config/ttk/ig-token`. | Measured |
| 2 | Business Discovery for other accounts, with the same token. | Public (API) |
| 3 | A public read of the reels grid (see the tool ladder below). | Public (scraped) |
| - | Something the user offers (a screenshot or an export of the account's own Insights): used when offered, never asked for. | Measured |

## Tool ladder

For public reads (rung 3 and scans of accounts Ali admires), in order:

1. **Claude Code:** the gstack `/browse` skill (never the Chrome MCP tools),
   then web search.
2. **Cowork or claude.ai:** the host's own browser tool, then web search.

Reel links the user names in the request are read like any other page. A
screenshot is used when offered, never asked for. When no rung reads an
account, say which rungs were tried and leave that account out; the scan
goes on with the rest.

About 30 reels per account per run, human pacing, one retry at most. Read
only: never like, comment, follow, DM or post.

## Producer notes

- `kitchen-hooks` writes the hooks. It reads the newest pattern report,
  reel scan and mined file from `../../data/` and builds from the pattern
  the evidence best supports.
- Patterns are the six in the writing floor ("Patterns that fit this
  account"). `vocabulary.json` holds the same six names, and a test keeps
  the two lists matched.
- From other accounts only the pattern name carries over. The words are
  rebuilt in TTK voice, and their colours, fonts and treatments never come
  with it.
- Cover text uses the TTK palette: brand teal or pink blocks with #32373C
  text, so reel covers read as one feed.
