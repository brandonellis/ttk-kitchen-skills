# Third-party notices

This repo has no licence of its own yet. The notices below cover the parts
that come from other people's work.

## Ootto-AI/claude-content-skills (MIT)

`kitchen-evidence/scripts/mine.py` is adapted from
`skills/hook-mining/mine_hooks.py` in
[Ootto-AI/claude-content-skills](https://github.com/Ootto-AI/claude-content-skills).
Its skeleton (load a CSV with unpredictable headers, rank by a metric,
bucket each hook by pattern, count recurring words, write JSON and a short
summary, a `--selftest` flag) is kept. What changed for The Toddler Kitchen:
patterns, words and metric rules now come from
`kitchen-evidence/references/vocabulary.json` per platform; the metric is
chosen by rule; fear, shame and hype patterns go to a re-engineer bucket;
headers match ignoring case, spacing and punctuation; failures exit with
clear messages; tests were added.

The original notice:

```
MIT License

Copyright (c) 2026 Ootto

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Methods credited, not copied

- **hook-mining** (Ootto-AI/claude-content-skills): the method of ranking
  real hooks, bucketing them by pattern, and remixing by keeping the
  structure while swapping the words. In `kitchen-evidence` (`mine`, and
  the remix rule).
- **reel-analyzer** (Ootto-AI/claude-content-skills): the idea of a
  structured, repeatable breakdown of one reel. In
  `kitchen-evidence/references/teardown.md`, rewritten with pin fields and
  per-input grading.
- **content-factory** (infometa/workbuddyskills) was read for ideas.
  Nothing is copied from it.

## coreyhaines31/marketingskills (MIT)

One method is adapted, in our own words, from
[coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills)
(`skills/copy-editing/references/content-refresh.md`): before a slipping
post is refreshed, list the searches it still earns clicks for, protect
those sections, and change one thing at a time. It is in
`kitchen-analytics/references/metrics.md` and `kitchen-analytics/SKILL.md`.
No text or code from that repository is included. Its licence is MIT,
"Copyright (c) 2025 Corey Haines".

The route for filling a pin template by named data field in
`kitchen-pins` (tag once, read the fields, fill with autofill, check the
first result alone), its cautions about generated designs redrawing a
photo, and the value that opens Canva's Pinterest publish screen come from
Canva's published skills,
[canva-sdks/canva-skills](https://github.com/canva-sdks/canva-skills)
(`canva-autofill`, `canva-template-autofill-setup`, `canva-product-ad`,
`references/publish-links.md`), read 2026-12-13. The publish value is
copied exactly; the rest is method, restated in our own words. Its licence
is Apache-2.0.

A review of coreyhaines31/marketingskills and of
[kostja94/marketing-skills](https://github.com/kostja94/marketing-skills)
(MIT, "Copyright (c) 2025 kostja94") also pointed us to several platform
pages. Facts taken from those pages are cited to the platforms themselves
where they appear.
