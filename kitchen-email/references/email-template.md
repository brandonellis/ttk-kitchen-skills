# Weekly email template and email voice

The fixed shape of every Sunday email: one featured recipe, a short
seasonal roundup and one dietitian tip, all skimmable on a phone. It gives
a lot without feeling like a lot, and it reads like Ali, never like a list
of links. The section order is fixed. The sale box appears only when a
sale window applies (`seasonal-calendar.md`). For colours, sizes and Kit
blocks, see `kit-layout.md`.

```
SUBJECT:  <one of 3 options, ≤60 characters>
PREVIEW:  <preview text, ≤90 characters, adds to the subject without repeating it>

Hi {{ subscriber.first_name }}!

[INTRO DRAFT - Ali to rewrite]
<2-3 sentences that preview what is inside>

NEW THIS WEEK                           (a teal ribbon on top of the photo)
<one large post image>
<Post title>                            (the email's biggest heading)
<2-3 sentence blurb>
<Lead-in:> <three short items>          (serving ideas, swaps or tips)
[ <Recipe name> ]                       (teal button, the only one)

[SALE BOX - sale weeks only]
<heading> <2-4 sentences about the 3x5 Dinner Prep Method> <pink button>

SEASONAL FAVOURITES                     (teal band)
<fun heading> <one-line intro>
<Group heading>                         (2-3 groups)
  <up to 2 photo tiles>
  <Recipe link> - <3-8 word note>       (3 links per group)

DIETITIAN TIP                           (bordered box)
[TIP DRAFT - Ali to approve]            (only while a curated tip waits)
<fun heading>
<one opening line>
<up to 3 bullets, each with a bold lead-in>
<Bonus: one fact>                       (optional)
<Try it with: 1-2 recipe links>

Have a great week!
Ali

[P.S. BOX]
P.S. <3x5 call to action, 1-3 sentences>
[ See the 3x5 Dinner Prep Method ]      (pink button)

<affiliate disclaimer, only if the email has an affiliate link>
<about-me bio, divider, social icons, footer: kept from her template>
```

## Three rules for the whole email

- **One job per section.** The hero sells one recipe. The roundup offers a
  few more for the season. The tip teaches one thing. The P.S. mentions the
  method. Nothing is said twice: the intro previews, it does not summarize,
  and a hook used in the intro is not used again below.
- **A recipe appears once.** The hero is not in the roundup. A recipe in
  one group is not in another. The tip's "try it with" links may point at
  a recipe from the roundup only when nothing else fits.
- **The hero is the loudest thing.** It has the only large image, the
  biggest heading and the only teal button. Everything in the roundup and
  the tip is a text link.

## Email voice (measured from Kit, 2026-10-22)

Ali's emails are chattier than her blog. Measured from 13 sent subject
lines and 3 full emails, these patterns override the blog profile for email
only:

- **Greeting:** "Hi {{ subscriber.first_name }}!" every time.
- **Sign-off:** "Have a great week!" (sometimes with a seasonal lead-in,
  like "Enjoy these sunny days and have a great week!"), then "Ali".
- **Exclamations:** more than the blog, about one per paragraph. Still warm,
  never breathless.
- **Emoji:** one at the start of the subject line, and one at the start of
  each of the two fun headings (seasonal favourites, dietitian tip). None
  in paragraphs, notes, buttons or the P.S. (5 of 13 measured subjects
  have one; the section headings follow the format Ali built by hand in
  December 2026.)
- **Openers:** seasonal and personal ("The crisp fall days are upon us and
  I am here for it!"), or a reader question ("Have any leftover
  zucchini?").
- **Blurbs:** "These [recipe] are..." or "This [recipe] is such a fun...",
  followed by what makes it easy and one nutrition or texture detail.
- **Button labels:** the recipe or post name, like "Watermelon Pizza".
- **Unchanged from the blog:** Canadian spelling (favourite, practise as a
  verb), spaced hyphen " - " and never an em dash, the RD framing, and the
  writing floor.

When newer emails show a different habit, the newest emails win. Note the
change in the handback so this section gets updated.

## Section rules

**Subject lines.** Write 3 options, each using a different catch from the
writing floor (curiosity gap, vivid specific, twist, claimed payoff). Keep
them ≤60 characters, use at most one emoji at the start, and no ALL CAPS.
Mark the one you recommend. The default names the featured recipe plus the
roundup's theme ("Cheesy popovers + my favourite holiday recipes").

**Preview text.** Adds what the subject left out, usually the tip ("Plus:
what to do when eggs are off the menu").

**Intro.** Two or three sentences that preview what is inside, in her email
voice. Ali rewrites this herself, so put a bold `[INTRO DRAFT - Ali to
rewrite]` line above it. Never invent anecdotes about her family or kids
("my oldest loved these!"). Her intros are full of those, which is exactly
why she writes them. Seasonal openers are safe: "Holiday baking season is
in full swing over here!" Keep it short enough that the hero photo starts
on the first screen of a phone.

**The hero.**
- **Which recipe,** in this order: the one Ali named for this email; else
  the newest post from the last 14 days that has not been in an email; else
  the best seasonal fit that has not been sent in the last 8 weeks.
- **The label** is "New this week" only when the post is from the last 14
  days. Otherwise it is "This week's pick". Never call an older post new.
  Either way it is the same teal ribbon across the top of the photo, so
  the featured recipe is announced before anything else is read.
- The heading is the post's title (you can drop the parenthetical). The
  image is the post's featured image (its `og:image`). If the post has
  none, leave the image out; never use a placeholder.
- The blurb is 2-3 sentences: what it is, why it helps a parent this week,
  and one specific detail from the post (freezes well, 20 minutes, little
  hands can manage it, iron-rich).
- **The mini-list** is a short lead-in and exactly three items taken from
  the post: ways to serve it, swaps, or tips. The lead-in is playful and
  says what the list is ("Dip, dunk or spread:", "Three ways to switch it
  up:"). Each item is 2-8 words. If the post does not offer three, use a
  different kind of list from the same post; never pad one.
- One button, labelled with the recipe name.

**Sale box (sale weeks only).** It sits between the hero and the roundup,
and the roundup drops to two groups so the email stays short. This is info
about the 3x5 Dinner Prep Method, tied to the occasion ("Black Friday", "a
fresh start for January dinners", "back-to-school weeknights"). Discount,
code and end date appear **only if Ali gave them** in the run. Otherwise,
describe the method and link to it without any sale claim. Never invent a
percentage or a deadline.

**Seasonal favourites.**
- A fun heading for the season or the occasion ("Deck the Plates!",
  "Lunchbox Season Is Here") and a one-line intro.
- **Two or three groups, three links each, nine at most.** A group heading
  names what the three have in common in a way that helps a parent choose:
  how long they take, when they are eaten, who can help ("Snacks in 5
  Minutes (or Less!)", "Cozy Holiday Breakfasts", "Baking with Little
  Helpers"). Never group by ingredient alone.
- Each link is the recipe's name (the short form of its title) and a 3-8
  word note taken from the post: the time, one pan, an iron boost, what
  kids can do.
- **Photos:** up to two tiles per group, six in the email. They are the
  featured images of that group's first two recipes, and each tile links to
  its recipe.
- **Leave out:** the hero; anything linked in a completed broadcast in the
  last 8 weeks; anything in an unsent draft from the last 3 weeks; anything
  on the calendar's "hold back" list for the month.
- Mix the meal types across the email. Nine muffins is not a roundup.

**Dietitian tip.**
- **One idea**, tied to the hero (its main ingredient, its texture, the
  skill it practises) or to the season (busy mornings, holiday treats,
  lunchboxes).
- A fun heading ("The Great Egg Strike"), one opening line, up to three
  bullets that each start with a bold lead-in, an optional "Bonus:" fact,
  and a closing line that links one or two recipes ("Try it with:").
  About 80 words.
- **Written as a pediatric dietitian speaks to a parent, through a
  responsive feeding lens** (`tip-lens.md`): the parent decides what is
  offered, when and where; the child decides whether to eat and how much.
  A tip makes feeding calmer and gives the parent something to do. It
  never pushes a child to eat, and never makes a food the problem.
- **Where the substance comes from:** established pediatric feeding
  guidance (the sources in `tip-lens.md`), and Ali's own posts where she
  has covered the topic, in which case her wording wins. Never a social
  post, a brand or a general parenting blog. Every statement can be traced
  to one of those; a number (an age, an amount, a count) appears only with
  its source. Note what each bullet rests on in the handback.
- **Out of bounds:** medical advice, diagnosis, supplements and doses,
  weight and growth talk, managing an allergy, and anything on the "never"
  list in `tip-lens.md`.
- **Every statement has a row in the tip's check**: what it rests on, the
  link, the passage that supports it and the dates (`tip-lens.md`, "The
  check"). The check is shown to Ali on the preview page.
- A curated tip waits for her approval, once per write-up: put a bold
  `[TIP DRAFT - Ali to approve]` line above it. A tip she has approved, or
  one in her own writing, carries no label.
- The topic cannot be supported from those sources: pick another topic.
  Never write a tip on judgment alone.

**P.S. box (every email).** One short call to action for the 3x5 Dinner
Prep Method, linked to the sales page. Rotate the angle week to week (see
the approved angles in `3x5-method.md`) so it doesn't read the same every
Sunday. In a sale week, the P.S. repeats the sale in one line instead.

**Affiliate disclaimer.** Include it only if the email has an affiliate
link. Copy the wording from her latest email exactly.

## Example P.S. lines (patterns to adapt, not copy)

- P.S. If 5pm is the hardest part of your day, my 3x5 Dinner Prep Method
  breaks dinner into three 5-minute steps you can do whenever you have a
  minute.
- P.S. One dinner for the whole family, with responsive feeding tips built
  into every recipe - that's my 3x5 Dinner Prep Method!

## Length

| Part | Words |
|---|---|
| Intro | up to 45 |
| Hero blurb and mini-list | up to 80 |
| Seasonal favourites (heading, intro, group headings, links and notes) | up to 130 |
| Dietitian tip | up to 80 |
| Sale box (sale weeks) | up to 60 |
| P.S. | up to 35 |

The body (greeting to P.S.) is 300-400 words, or up to 430 in a sale week.
Parents read this on their phone on a Sunday, so short beats complete. When
a part runs over, cut inside that part; do not borrow from another.
