# Idea scoring - what to make next

Loaded by `kitchen-analytics` in `ideas` mode. The script
(`scripts/analyze.py ideas`) does the scoring from one table; this file says
how to fill the table and how to read the result. Weights and steps are in
`rules.json`; change both together.

A score orders the list. It does not decide. Alison picks what gets made,
and any idea she wants to make for her own reasons is a good idea. "Low
demand" describes how many people are searching, never the food.

## The table (`ideas.csv`)

One row per idea. Write it to a working folder outside the skill.

| Column | What goes in | From |
|---|---|---|
| `idea` | The idea as Ali wrote it | the ideas list |
| `status` | Its status in the list, as written there. A twin already out goes here as "already posted <date>" | the ideas list |
| `search_term` | The words a parent would type. Rewrite a clever name into a plain one, and say so in the brief. | judgment |
| `google_interest` | The idea's average index over the last 12 months, in the same chart as the anchor term | Google Trends, through the connected platform when there is one (`sources.md`) |
| `google_anchor` | The anchor term's average index in that same chart. The script divides the idea by it | Google Trends, the same chart |
| `google_trend` | `Rising`, `Steady` or `Falling` over the last 12 months; `Too small to tell` when the line is mostly zero | Google Trends |
| `seasonal` | `Yes` when the 5-year chart shows the same peak each year | Google Trends |
| `google_peak` | The date of last year's peak, for seasonal ideas | Google Trends |
| `pinterest` | The idea's index in the same chart as the anchor term, read the same way for every idea (the average over the chart's window). `0` when Pinterest shows the term but too few searches to chart; empty when no reading could be taken | Pinterest Trends |
| `pinterest_anchor` | The anchor term's index in that same chart | Pinterest Trends, the same chart |
| `shorts_typical_views`, `long_typical_views` | The median views of the top Shorts and of the top long videos for the term | YouTube search |
| `instagram_reel`, `instagram_plays` | The account's closest reel and its views. When the account was read and has no reel like it, write `none` for the reel and leave the views empty. When the account could not be read, leave both empty | the connected Instagram account, or the newest snapshot in `../kitchen-evidence/data/` |
| `typical_reel_plays` | The account's median reel views (or pass `--typical-reel`) | the same source |
| `own_page`, `own_page_views` | A page on the same theme and its weekly views, or a search the site already shows up for | the newest week file; Search Console |
| `ties_to` | `freebie` when it fits the audience of an existing free download; `product` when it is a family dinner that fits the paid dinner method; `both`; or empty. Only these three words count; anything else scores nothing and is named in the file's `warnings` | `../kitchen-email/references/3x5-method.md`, the forms table |

A reading that could not be taken is left empty. An empty cell scores
nothing and is said out loud in `why` as "no reading"; it is never
estimated, and it is never worded as a finding. "Too few searches" is a
finding, so it needs a reading of `0`, not an empty cell.

An idea with every reading empty gets the verdict **Not scored**: nothing
is said about its demand, and it sorts below "Low demand" so nobody takes
the two for the same thing. Its `why` names what stopped the readings (for
example an anchor that reads zero in the chart).

## Taking the readings

- **Both trend tools are indexes, not counts.** A value is a share of
  searches, rescaled so the highest point in the chart is 100. A zero means
  too little data, not no searches.
- **Only numbers from the same chart compare.** So every chart includes one
  anchor term (the suite uses `toddler snacks`), and every reading is the
  idea's value in a chart where the anchor is also drawn. Google compares up
  to five terms at once: the anchor plus four ideas per chart. Record the
  anchor in the saved file.
- **The score uses the idea as a percentage of the anchor**, idea over
  anchor times 100, which is why the anchor's own reading goes in beside
  each idea (`google_anchor`, `pinterest_anchor`). One very popular term in
  a chart shrinks every other line in it, the anchor included, and the
  ratio undoes that: an idea at half its anchor scores the same whichever
  chart it was read in. An idea can pass 100 when it out-draws the anchor.
  When a table has no anchor column, the script takes the reading as
  already being that percentage (an anchor of 100), so only leave the
  column out when the readings were divided before they were written down.
  An anchor that reads zero in a chart cannot be divided by: the reading is
  dropped and said in `why`; redo that chart with fewer or smaller terms.
- **Typical means the median.** One viral video is not the appetite for a
  topic. Note when fewer than five videos exist: "few videos, treat as
  rough".
- **Check for a twin.** Before scoring, look for a live post or reel on the
  same dish (the site's search, the snapshot). A twin goes in `status` as
  "already posted <date>", and the script sets it aside as "Already made".
  The script reads `status` only, in whole words (posted, published, live,
  done, already), and skips a status that negates them ("Not posted yet",
  "To be published"). The name of the closest reel never marks an idea as
  made.

## The score (0 to 100)

| Part | Points | What earns them |
|---|---|---|
| Search demand | 30 | The Google reading as a percentage of the anchor, in steps (40 percent of the anchor or more earns all 30). Rising adds, falling takes away. |
| Pinterest demand | 20 | The Pinterest reading as a percentage of the anchor, in steps (level with the anchor or above earns all 20). |
| Video appetite | 15 | The better of the two typical view counts, in steps. Also names the format people watch: Shorts or long. |
| Own proof | 25 | The closest reel against the account's typical reel, plus a page on the same theme that already draws visits. |
| Business value | 10 | Ties to a free download or to the product: 5 for one, 10 for both. |

Own proof weighs almost as much as search demand on purpose: what this
audience already chose is the most reliable signal the suite has
(`../../kitchen-hooks/references/performance-and-trends.md`). Published
models score demand, business value and the chance of ranking. This one
leaves ranking out because nothing connected can measure it; when a search
is plainly held by large sites, say so in the brief.

The page shows each idea's parts, so nobody has to trust the total.

## Verdicts

| Verdict | Rule |
|---|---|
| Make now | Seasonal, worth making (20 points or more), and the publish-by date is within three weeks or already past, with two weeks or more to the peak. |
| Strong bet | 55 points or more. |
| Worth testing | 35 to 54 points. |
| Late this season | Seasonal, worth making, and under two weeks to the peak: too late to be found in search this year. A reel or an email is still on time, and a post published now is in place for next year. A peak that fell today or yesterday still counts as this season. |
| Next season | Seasonal, worth making, and the peak is most of a year away (more than 300 days). |
| Low demand | Under 35 points, with at least one reading taken. |
| Not scored | No reading could be taken at all. Says nothing about demand. |
| Already made | The status says it is out. |

Any other seasonal idea keeps the verdict its score gives it and shows its
publish-by date. A seasonal idea whose peak date is missing or cannot be
read as a date (write `Dec 20, 2025` or `2025-12-20`, not "December") gets
no publish-by date, and its `why` says so.

**Publish-by** is last year's peak date, moved to its next occurrence, less
45 days. Pinterest's own guidance is to launch four to six weeks before a
big moment (create.pinterest.com/blog/leverage-seasonal-trends-moments,
2025-08-27); Google only says "a little before people are searching".
Forty-five days covers both and the slow first week many fresh pins have.
A new post can take months to rank fully, so for search the honest promise
of a seasonal post is next year as much as this one. For a holiday whose
date moves, anchor on the holiday, not on last year's peak, and say so.

## Reading the result

- Order: Make now first, by score; then Strong bet; Worth testing; Late this
  season; Next season; Low demand; Not scored; Already made last.
- Name the ideas that are not scored and the reading each is missing. They
  are open questions, not weak ideas.
- In the brief, lead with the dated work, then the two or three strongest
  bets, each with the reason in one sentence and the format to shoot.
- Say what moved since the last ideas file when one exists: new ideas,
  verdicts that changed, and why.
- Every reading is Public; own proof is Measured or Public as the snapshot
  graded it; the verdict itself is Inferred, and is written as a
  suggestion.
