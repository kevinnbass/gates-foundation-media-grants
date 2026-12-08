# Method

## IRS source

The source is the grants and contributions paid during the year section of
the Bill & Melinda Gates Foundation's public Form 990-PF filings, EIN
56-2618866, for tax years 2015 to 2024. Every row of every year
is read from its return's public XML. The table follows the filed grant order
and keeps repeated grants. Each year's grants add to the return's own total
line. The IRS index lists two electronic returns for 2017. The
tables use the later one, object ID 201941489349100174. All returns are listed
in [data/returns.tsv](data/returns.tsv).

The columns `source` and `purpose_source` identify the return as the source
of the row and its program area. Every grant in both tables has a filed
program area. The figures use a country label for each organisation. A label
can describe a group whose affiliated payees filed different addresses.

## Eight-year paid figure

In the tables under [method/](method/) and in the reasons of the published
roster, "audit" and "audit finding" mean the third model reading described
below and its findings. No person and no independent party audited the figure
or the data.

[method/reader_brief.txt](method/reader_brief.txt) is the readers' brief
adapted for this repository. Its class definitions are word for word the ones
both readers had. The rest was rewritten: file locations and working
directions were removed.

## Readers, rulings and lookup

Two model readers worked apart in each batch and assigned each exact filed
name to a news outlet, journalism organisation, other media producer or
other payee. They assigned the same four-way class to 5,922 of the
5,934 filed names, and agreed on inclusion for 5,925.
Intersection and totals use exact filed names. The
[reader brief](method/reader_brief.txt) gives the initial instructions.

The author ruled on disagreements, on names either reader put in a media
class and on names with at least $250,000 in grants when either reader
was unsure or could not identify the payee. The author also acted on
additional findings, including names identified during lookup. The published
roster records the class from each reader and the final name, class and reason
where ruled. Labels group spelling variants, affiliates and funds dedicated
to one operation. The final rule excludes educational providers, reference
publishers, film support groups and communications firms working for
clients. It leaves out borderline cases. The author ruled on 6 December 2026
to include TED as a media producer and Africa No Filter as a journalism
organisation in the relevant tables.

Lookup used the foundation's grant list and, where needed, organisations'
own pages. Of 183 names looked up, 182 were identified.
The remaining name accounts for $100,000 and was left out. The
grant table is built by an exact join of the filed payee name to the roster.
Every grant of a payee in one of the three media classes counts.

## Third reading and page checks

A third model reader re-read inclusions and looked for missed recipients
among exclusions. It read selected exclusions in several groups, including
a random sample, and checked the totals and wording of the earlier figure.
A parallel reading of the foundation's list checked inclusions and sampled
exclusions. Its findings also informed the paid classifications. The lists
record 36 findings on the tax return table and
66 on the grant list, each with its disposition and
the action taken. The dispositions describe the earlier rounds in which
they were written. The final classifications reflect later rulings as well.
For example, International Documentary Association and Ikana Media were
left out after application of the narrower rule.
[Tax return findings](method/audit_findings_tax_returns.tsv),
[grant list findings](method/audit_findings_grant_list.tsv) and
[changes from the previous paid figure](method/changes_from_previous_version.tsv).

Model readers checked organisations' own pages for 31 entries.
Each entry names the finding, organisation, class proposed, confidence, the
relied on page address where available, and the recorded decision. Two checks
under C05 share a group decision. The TED entry points to the main grant list
finding E0320. A blank address means no page supplied the evidence relied on.
[Page checks](method/checks_of_own_pages.tsv).

## Comparison with the foundation's list

The foundation's own downloadable grant list was marked “Updated 1 December, 2026”. The figure uses the media grants with commitment dates in the same years
as the tax returns. A commitment date and a payment year measure different
events. The shared period has 95 organisations in both sources and
their assigned names and classes agree. 12 appear only in the
paid table for that period, and 3 only in the commitment
list for that period. The source comparison against the full list, which
includes years outside this window, found 103 organisations on
both and 4 on the returns only. The published comparison
input retains the grant IDs,
dates as years, listed grantee names, grouped names, classes and amounts.
[Foundation grant list](https://www.gatesfoundation.org/about/committed-grants/download).

## Limits

This was draft work by model readers with rulings. No person checked the
figure or data, and the changes after the third reading did not receive
another such reading. Some classifications relied on the names or available
descriptions, and some entities lacked information about their main activity.
The figure counts payments by recipient, regardless of the grant's purpose.
Indirect payments, sponsorships and contracts are outside its scope.
A grant record shows money and its stated purpose, not what an outlet published.

## Ten-year paid figure

### Source and readers

The 10 returns give 40,809 rows, including
2,783 filed names in 2015 and 2016 that do not
appear in the later returns. The 2017 to 2024 slice
contains the corrected eight-year figure's grants in the same order.

Two model readers working apart classified the additional names. They
assigned the same class to 2,774 and agreed on inclusion for
2,777. Across all 8,717 names, the two readers
assigned the same class to 8,696. The [reader brief](method/reader_brief_2015_2016_names.txt)
says the older returns cut names at 35 characters. Many names
are shortened. The longest filed name in those returns has
75 characters.

### Rulings and lookup

The author ruled on class disagreements and reviewed every proposed media
payee. An organisation already ruled on the foundation's own grant list
keeps that ruling and its label. The [ten-year classifications](data/paid_2015_2024/payee_classification.tsv)
record 380 rulings. The grant rows join to the classifications
on the exact filed name. Filed variants and dedicated funds can share a
label. Borderline cases are left out.

The [combined lookup](data/paid_2015_2024/lookup_payees.tsv) covers
280 filed names and records 202 identified
through the foundation's list, public registers or organisations' own pages.
Of the unidentified names left out, 77 account for
$307,808. For 76 of those names,
every grant was an employee matching gift.

### Third reading

The third model reader re-read 57 new names counted as
media at the time. It also read 790 distinct new names
that were left out. The four groups overlapped. They covered the
300 largest by dollars, a seeded random sample of
400 of the rest, 105 with a media word or
broadcast call sign, and 22 ruled out after at least one
reader called them media. The reader proposed 0 additions
from the random sample. The [reading counts](method/third_reading_2015_2016_counts.tsv)
give the group sizes and the sample result.

The [findings table](method/audit_findings_2015_2016_names.tsv) gives a
decision for each of the 15 findings. It records
4 applied, 1 taken out,
6 kept with a reason and 4 marked
as no change.

### Employee matching gifts

The 2015 and 2016 returns name the charity chosen by
each employee in 3,033 separate rows. The later returns put
these gifts in payments to giving platforms. To apply the same rule across
the period, the builder leaves out the 56 itemised
matching gifts to media-class payees. These total $197,880 for
34 organisations. 24
of those organisations have no other grant and do not appear on the figure.
The rule changes which rows count. It keeps the payee's class.

### Limits

No person checked the figure. The table after the third reader's findings
and after the matching gift step was not re-read. Whether an earlier return
than 2015 exists in a file a script can read is undetermined.
The returns record program areas. They give no account of what an outlet
published. The figure excludes indirect payments, sponsorships and
contracts.

## Grants committed

### Source

The foundation's [downloadable grant list](https://www.gatesfoundation.org/about/committed-grants/download) is marked
“Updated 1 December, 2026”. The saved file contains 42,796 grants dated
1994 to 2026, with 13,731 distinct grantee entries
including the blank name. The published table keeps the list's order and
each listed name, place and amount. The purpose text is omitted; every
other column is published as listed. The source note records the
saved file's name, size and SHA-256. The foundation replaces this file over time.

### Readers and rulings

Two model readers worked apart. They used the listed names, places, websites,
topics and purpose excerpts. They assigned the same class to 13,703
of the 13,731 distinct entries and agreed on media inclusion for
13,708. The [reader brief](method/reader_brief_committed.txt)
preserves their class definitions. The published rulings applied a narrower
rule to some cases in the media producer class.

The author ruled on disagreements, names the readers put in a media class
and some unidentified grantees. The [classifications](data/committed/grantee_classification.tsv)
record 262 such rulings, with the reason for each. The author also
ruled to include TED and Africa No Filter. Each grant joins to the classification
by its exact listed grantee name. The figure groups alternate names and funds
dedicated to one organisation. The [exclusions](expected/committed/left_out_by_rule.tsv)
show 56 names that at least one reader put in a media class and
the rule leaves out.

### Third reading and page checks

Another model reader re-read inclusions and looked for missed recipients
among exclusions. That reading covered the largest excluded grantees, a
random sample of the rest and exclusions whose names suggested media work.
It also compared similar organisations on different sides of the rule and
recomputed the totals for the earlier figure.

The [grant list findings](method/audit_findings_grant_list.tsv) record
66 findings, including 16 marked as errors and
50 as qualifications, with a decision for each. The
[page checks](method/checks_of_own_pages.tsv) record 31 entries.
Readers used organisations' own pages to address findings that needed more
evidence. A blank address means no page supplied the evidence relied on.
The [changes table](method/changes_from_previous_version_committed.tsv)
shows the changes in grant counts and amounts by organisation.

### Comparison with the eight-year paid figure

For 2017 to 2024, the foundation's list shows
$240 million committed to media organisations. The tax returns show
$238 million paid. There are 95 organisations in both tables
for that period, 12 only in the paid table and 3
only in the grant list. Across all years of the grant list, 103
organisations appear on both the committed and eight-year paid figures. Each shared organisation has the same
name and class in both.

### Limits

The list covers only the foundation and ends at its update date. The figure
counts direct grants by recipient, whatever the purpose. It excludes
indirect payments, sponsorships and contracts. It also excludes 3
grants that lack a grantee name. Each organisation has one assigned country
on the figure. No person checked the figure or its data. The changes after
the third model reading did not receive another such reading.

## Figures as posted

The figures under [posted/](posted/) count grants on the foundation's list of committed grants, as saved and published
in [data/committed/](data/committed/). A grant counts as a grant to a media organisation when its exact listed grantee name is
classed as a news outlet, a journalism organisation or another media producer in the
[classifications](data/committed/grantee_classification.tsv), by my count, as for the committed figure above. Grants are summed
by the organisation they are grouped under. Each folder's `derive.py` makes every count by script and writes it to `facts.tsv`
with how it was made; `rows.tsv` lists the grants it counts.

### How each count is made

- **The ten news outlets with the most committed.** News outlets ranked by the total committed to each. NPR is first with $26,085,165; the ten together have $122,757,719 in 81 grants. The tenth and eleventh are not tied: the eleventh, Le Monde, has $7,338,232.
- **Media grants by the year of the grant.** Every media grant counted whole in the year of its date, split by class. The largest year is 2016, with $47,253,780; $345,271,913 of $574,119,441 is in grants dated from that year on. The last year runs to the list's update date.
- **Committed to media organisations since January 2025 (two panels).** Grants dated January 2025 or later: $58,129,020 committed to 51 media organisations in 64 grants, with every organisation listed by the year of its grants. An organisation with grants in both years is listed under each (10 are).
- **Media grants by the region each grant is labelled as serving.** Each grant divided equally among the regions it is labelled as serving; where the grantee is located is the country the list prints on the grant's row. Of $175,225,025 in grants labelled as serving AFRICA, 50.3% is committed to grantees located in Africa. The map of countries to regions is in the folder's `derive.py`. The column `region_served` is the foundation's label for the grant, not a place of spending. Grants labelled as serving GLOBAL ($113,107,348) or OCEANIA ($185,788) are not drawn.
- **Six of its media grants in the foundation's own words.** The foundation's own pages for six of its media grants, chosen by the author for the plainness of their words: a selection, not a sample. Together the six grants are $11,506,420 committed. Each cell is a crop of the foundation's page for the grant, as a browser drew it when the page was fetched; `input/pages.tsv` gives each page's address, the time it was fetched and the SHA-256 of the capture. The captures are not published.
- **Media grants filed under Global Policy and Advocacy.** Grants to news outlets and journalism organisations by the division the list files them under, a grant filed under several divisions divided equally: $257,979,267 of $383,241,242 (67.3%) is filed under "Global Policy and Advocacy". The column `division` is where the foundation's list files a grant today. Sums are exact fractions printed to the nearest dollar. On the whole list the same division holds 4.6% of the dollars.
- **The fifteen largest grants to media in the foundation's own words.** The fifteen largest single grants to media organisations, $113,779,977 together, each with its purpose as the list prints it. Ties are broken by grant id; the sixteenth is not tied ($4,862,160).

### Quoted purposes

The list's purpose column is not published here. The figures print purposes in three places: one grant's purpose in a note
under the top ten, the fifteen largest grants' purposes, and the six pages, which show their purposes as the foundation's
pages print them.
Each folder's `quotes.tsv` holds them exactly as printed. The builder of this update compared them with the saved download
named in `data/committed/SOURCE.tsv` by script, and every one matched.

### Records and reproduction

Each folder's `record.tsv` has one row for every element of the picture: its text as printed, the facts it states and
where they come from. A script checks that each fact appears in the text and that no other number does without a stated
source. On one figure a name is printed with a straight apostrophe where the classification has a curly one; the record
says so. The figures' build scripts are published as they were used, changed only so that they run from this repository;
each `REPRODUCE.md` lists the changes. The pages they write are byte-identical to the pages the posted pictures were
rendered from, except for the figure of six pages, whose page now embeds the repository's fonts in place of the system's.

### Limits

No person checked these figures or their tables. The counts were recounted by script from the published tables. The
classification of grantees is the same draft classification as for the committed figure. A grant record shows money and its
stated purpose, not what an organisation published. The foundation replaces its list and its pages over time.
