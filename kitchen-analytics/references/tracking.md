# Tracking - what can be measured, what cannot yet, and the fixes

Loaded by `kitchen-analytics` in `tracking` and `funnel` modes. The link
standard in section 1 is the one every skill that writes a link follows:
`kitchen-email` reads it here, and `kitchen-pins` carries the pin row in
its Pinterest profile (`../../kitchen-evidence/references/platforms/pinterest.md`).
Facts about named tools were checked on 2026-11-29; each carries its source.
An item marked "test first" is not documented by the vendor and needs one
real check before anyone relies on it.

The skill never changes a setting. It checks what it can read, and writes a
fix list that says who does each fix: Ali (settings in her own accounts) or
Brandon (the site and Google Analytics).

## 1. The link standard

A visit is only credited to the right place when the link that brought it
says where it came from. One standard for every link the suite writes or
recommends:

| Where the link sits | `utm_source` | `utm_medium` | `utm_campaign` | `utm_content` |
|---|---|---|---|---|
| A pin | `pinterest` | `social` | the post slug | `<angle-slug>-<yyyymmdd>` (as `kitchen-pins` already writes) |
| Any email from Kit | `kit` | `email` | set by Kit | not set |
| The Instagram bio link | `instagram` | `social` | `bio` | what the link is for, for example `latest-recipe` |
| An Instagram story link | `instagram` | `social` | `story` | `<post-slug>-<yyyymmdd>` |
| A link sent by a comment automation | `instagram` | `social` | `dm` | `<post-slug>-<yyyymmdd>` of the reel |
| A Facebook post | `facebook` | `social` | the post slug | `<yyyymmdd>` |

Rules:

- Lower case, hyphens, no spaces. `Instagram` and `instagram` are two
  different sources to Google Analytics.
- `social` and `email` are the medium values Google Analytics' channel
  rules recognise, so every tagged visit lands in the right channel.
- **Email is tagged by Kit, not by hand.** Kit's setting "Automatically
  append UTM parameters to email links" (Settings, Advanced, Advanced
  Tracking) adds `utm_source=kit` and `utm_medium=email` and a campaign
  made from the subject line to every link in a broadcast or sequence. It
  must be on before an email is sent. `kitchen-email` therefore writes
  plain links.
- **Never tag a link from one page of the site to another.** A tagged
  internal link starts a new visit and replaces the real source with the
  tag.
- No personal data in any tag.
- **Pinterest also tags organic pins by itself**, as `utm_source=Pinterest`
  and `utm_medium=Organic` (Pinterest Help, help.pinterest.com/en/node/4228;
  the switch is under Business settings, "URL parameters for organic
  content"). That is useful for older pins that carry no tag. It also means
  one platform can arrive under two spellings, so every Pinterest count in
  this skill matches the source `pinterest` in any letter case, whatever
  the medium. Which of the two wins on a pin that carries the suite's own
  tags is not documented: check one tagged pin's visits and say what you
  found.
- A tagged link to the site also fills in Kit's sign-up attribution when
  the visitor signs up on a Kit form, so one tag feeds both tools.

## 2. The audit (`tracking` mode)

Check each line through the connected platforms in `sources.md`. Mark it
ready, a gap, or "could not check from here" when the platform it needs is
not connected in this chat.

| # | Check | How to check | Whose fix |
|---|---|---|---|
| 1 | Google Analytics, Search Console and Kit can be read in this chat. | A one-row read from each. | Ali or Brandon, per connector |
| 2 | Pin links are tagged. | Sessions whose source is `pinterest` (any letter case) with a `utm_content` value, in the last 4 weeks, against all Pinterest sessions. | none: `kitchen-pins` does this |
| 3 | Email links are tagged. | Sessions with `utm_source=kit` in the days after the last broadcast. None, while the broadcast shows clicks: the Kit setting is off. | Ali |
| 4 | Instagram links are tagged. | Sessions with `utm_source=instagram`. Then the bio link and the comment automation's links themselves, as Ali reads them out. | Ali |
| 5 | Sign-ups have a source. | The "no source recorded" share in `signup-sources`. Over a quarter is a gap. Then list every tool that collects an email and passes it to Kit (pop-up or recipe-saving plugins, a comment-to-message tool, a quiz), because those arrive with no source. | Brandon, with Ali |
| 6 | A sign-up is a key event in Google Analytics. | Key events by name: look for a form-submit event on the Kit forms. | Brandon |
| 7 | A click on the buy button is a key event. | Key events by name (section 3). | Brandon |
| 8 | Sales can be read. | `list_purchases` returns the product's sales. | Ali (the connector) |
| 9 | AI assistants are their own channel. | A custom channel group exists, or the skill builds the row from session source each run (`sources.md`). | Brandon |
| 10 | Ad revenue reaches the weekly review. | `sales.ad_weeks` in the newest week file: how many of the last 4 weeks have an amount (each week's amount is carried forward in `home.weeks[]`). It has no connection, so it is the one number that is asked for. | Ali |
| 11 | Nothing is counted twice. | Outbound clicks and form submits compared with Kit's own counts for the same days. A count near double means two plugins are tracking the same thing. | Brandon |
| 12 | Every social platform in use is connected. | Which of Instagram, Pinterest, YouTube and TikTok return numbers. | Ali |
| 13 | The Pinterest profile is set up, once. | Read the public profile: the site is claimed (Pinterest's own advice, and what ties visits to the account), the display name says what the account offers, the bio says who it is for and points to a free download, board names carry keywords, and a pin saved from a recipe post shows the recipe's details drawn from the page (a recipe rich pin; if it does not, list it for Brandon to check the page's recipe markup against Pinterest's current help page, since how rich pins are switched on has changed). Report what is there; the wording is Ali's. | Ali |
| 14 | The confirmation email comes from the site's own address. | In Kit, the sender of the confirmation email: an address on the site's domain, set up and verified there, not a free mail address. Kit names a free mail sender as one reason confirmation emails land in spam (help.kit.com/en/articles/2502655-the-confirmation-email, as read 2026-12-13). Worth checking first when the share that confirms is low. | Ali, with Brandon for the domain records |
| 15 | A published recipe carries its recipe details once. | Open the newest recipe post's live page: one block of recipe details in the page's data, matching the card a reader sees. Two blocks, or none, goes to Brandon. | Brandon |

For each gap write: what it is, what it hides ("affects"), the fix in one
sentence, and who. Order the list by what it hides, costliest first: a gap
on the path to a sale outranks a gap in a nice-to-have.

## 3. The path to a sale

The product is sold on a Kit product page, on Kit's address, not on the
site. That shapes everything:

- **Google Analytics cannot follow a visitor onto the Kit page.** Following
  across two addresses needs the same Google tag on both, and Kit documents
  analytics tags for landing pages only, not product or checkout pages
  (help.kit.com; support.google.com/analytics/answer/10071811). Do not add
  the Kit address to cross-domain settings: that would switch off the
  outbound click that step 2 below depends on.
- **A Kit purchase carries no source.** Kit records where a sign-up came
  from, never where a sale came from. Its revenue-by-source report exists
  only on the Pro plan, through Kit's own pixel on the site.

So the path is read in two halves, and joined by time, not by person:

| Step | Read from | State without any set-up |
|---|---|---|
| 1. Visits to the site | Google Analytics | measured |
| 2. Visits to the sales page | Google Analytics, views of the sales page path, by source | measured |
| 3. Clicks on the buy button | Google Analytics, once the key event below exists | not tracked |
| 4. Purchases | Kit, `list_purchases` | measured |

`funnel.csv` holds those four rows in that order. Step 3 stays in the table
with an empty count until it is measured, so the page shows "Not tracked
yet" and never a zero.

**The fix for step 3 (Brandon, no code).** Google Analytics already records
a `click` event with the link's address whenever a visitor follows a link
to another site, as long as enhanced measurement is switched on for the
site's data stream (check that first). In Google Analytics:
Admin, Data display, Events, Create event. Name it `buy_button_click`;
conditions: `event_name` equals `click`, and `link_url` contains the
distinctive part of the Kit product link. Turn on "Mark as key event". It
counts from the day it is made, not before. Do not mark the plain `click`
event: that would count every outbound link on the site. Give the top and
bottom buttons different `id` values so the event can be split by button.
Google documents the mechanism; this exact recipe is ours, so check it in
the realtime view on a phone and a computer before trusting it.

**Optional, test first: count purchases in Google Analytics too.** A Kit
product can send the buyer to an address of the seller's choice ("Go to
URL"). Pointed at a thank-you page on the site, with a key event on that
page view and the Kit address listed under unwanted referrals, a purchase
would show up beside its original source. Kit does not document when the
redirect fires or what it passes, and it appears to replace "send a file"
as the delivery method. One test purchase settles it. Until then, Kit is
the record of sales.

**What stays unknown either way:** which visit produced which sale. Say so
in every `funnel` brief. With a handful of sales a month, read the path as
rates between steps over four weeks or more, and name the sources of
sales-page visits, not "the source of sales".

## 4. Sign-ups

- Kit forms and landing pages record the referring page and any tags on the
  link by themselves. Each form's "attribution breakdown" in Kit (last 90
  days) shows visitors, subscribers and the share who signed up.
- A tool that collects the email itself and passes it to Kit by API leaves
  no source. The fix is in that tool: have it apply a Kit tag naming itself
  (for example `source-popup`), so those subscribers can at least be counted
  apart. That is a settings change for Brandon or Ali, depending on the tool.
- Comment automations: Instagram allows one automatic private reply to a
  comment within 7 days, and more only after the person answers
  (developers.facebook.com, checked 2026-11-29). An email collected inside
  the message by the automation tool arrives in Kit by API, already
  confirmed, with no source of its own: count it under the tool's name.

## 5. Privacy and care

- Aggregates only in any saved file. Counting subscribers per source
  happens in the session; no email address, name or single subscriber's
  referrer is written down.
- No account id, property id, tag id or API key in any file or page.
- Analytics only counts visitors who accepted analytics cookies where a
  consent banner asks. Site totals are a floor, not a census.
