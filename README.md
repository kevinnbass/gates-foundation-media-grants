Draft. A third model reader re-read the list in both directions; not checked by a person, and not independently audited.

# Gates Foundation grants to media organisations

Two figures from two sources: what the foundation's own list shows as committed, and what its tax returns show as paid.
A commitment is a promise that can be paid over several years.
A payment is what a tax return reports for one year.

## Grants committed to media organisations, 1997 to 2026

[Open the committed figure](figure/gates-media-1997-2026-committed.png)

<!-- committed figure summary -->
The Bill & Melinda Gates Foundation's own list shows $574,119,441 committed to 184 media organisations in 524 grants, from 1997 to 1 December 2026.

- News outlets received commitments of $283,211,292 in 284 grants to 97 organisations.
- Journalism organisations received commitments of $100,029,950 in 112 grants to 35 organisations.
- Other media producers received commitments of $190,878,199 in 128 grants to 52 organisations.

These grants were 0.54% of the $105.7 billion on the list. The largest recipient was BBC Media Action, at $64,067,645.
<!-- end committed figure summary -->

![Grants committed to media organisations, 1997 to 2026](figure/gates-media-1997-2026-committed.png)

### What counts

The figure counts every grant on the foundation's list to an organisation
classed as a news outlet, a journalism organisation or another media producer.
It counts grants to a qualifying organisation regardless of their purpose.
Several listed names can belong to the same organisation. BBC Media Action
and the BBC appear separately.

The rule leaves out universities, research bodies, think tanks, charities and
advocacy groups that use media in their work. It also leaves out education
providers, makers of instructional video or school software and games,
book and reference publishers, film festivals, fiscal sponsors and funders
of other people's films, and firms that make content or campaigns for clients.
Borderline cases are left out. The author ruled to count TED and Africa No Filter.

### Limits

The foundation's list is marked “Updated 1 December, 2026”. The last year runs to
that date. The figure excludes money that reached an outlet through another
recipient, sponsorships and contracts. It also excludes 3 grants
worth $1,347,648 that name no grantee. The chart uses one country per
organisation. The source table retains the place listed for each grant.
The foundation replaces its list over time. No person checked the figure.

## Grants paid to media organisations, 2017 to 2024

[Open the figure](figure/gates-media-2017-2024-paid.png)

<!-- figure summary -->
The Bill & Melinda Gates Foundation reported paying $237,995,284 to 107 media organisations in 434 grants in tax years 2017 to 2024.

- News outlets received $124,578,441 in 247 grants to 64 organisations.
- Journalism organisations received $41,036,262 in 86 grants to 18 organisations.
- Other media producers received $72,380,581 in 101 grants to 25 organisations.

These grants were 0.55% of the $42.9 billion recorded on the returns. The largest recipient was BBC Media Action, at $15,013,491.
The foundation's own list reports $240 million committed to media organisations over the same years.
<!-- end figure summary -->

![The figure: grants paid to media organisations, 2017 to 2024](figure/gates-media-2017-2024-paid.png)

### Known error in this version of the figure

The second note on the figure says that where the returns give a program
area (2020 to 2024), 63% of these dollars were filed under Public Awareness
and Analysis. That sentence is wrong in two ways. The program-area text of
this table for 2020, 2022 and 2023 came from a second extraction, and it
differs from the returns' own text in 4,807 rows. With the returns' own text
the share for 2020 to 2024 is 62%. The returns give a program area in all
eight years, and over 2017 to 2024 the share is 52%. No name, amount, count
or total on the figure changes. A corrected figure will replace this one.

### What counts

The figure counts grants the foundation reported as paid directly to a news
outlet, a journalism organisation or another producer of media for the public.
For a qualifying organisation, all its grants count. Filed payee names that
refer to the same operation or its dedicated fund can share a label. Each
organisation has one country label. BBC Media Action and the BBC appear
separately.

The rule leaves out universities, research bodies, think tanks, charities and
advocacy groups that use media in their work, education providers, makers of
instructional video, school software and games, book and reference publishers,
film festivals, fiscal sponsors and funders of other people's films, and
firms that make campaigns or content for clients. Borderline cases are left
out. The author ruled to count TED and Africa No Filter. Africa No Filter
appears in the foundation's commitment list and has no row in the paid media
grant table.

### Limits

The figure covers only the Bill & Melinda Gates Foundation and the tax years
shown. It excludes indirect payments, sponsorships and contracts. One
unidentified payee was left out. Only the stated program area is available
for some years. On 6 December 2026 every year of the grant table was
compared with its return. The names, amounts and order of all 31,917 grants
are the returns', and each year's sum equals the return's own total line.
The program-area text is the exception described above. Earlier filings are outside this table.
The model readers' findings describe earlier tables. The changes that followed
were not re-read by another reader.

A grant record shows money and its stated purpose, not what an outlet published.

## Reproduce

```sh
python3 --version
python3 -I reproduce.py --verify-files
python3 -I reproduce.py --figure all
```

Use Python 3.10 or newer. The last command writes a new folder under `out/`.
It rebuilds the media grants, organisations, exclusions, facts, HTML and
figure ledgers for both figures. Run `python3 -I reproduce.py` for the paid
figure or `python3 -I reproduce.py --figure committed` for the committed
figure. See [AGENTS.md](AGENTS.md) for the optional steps.

## Data provenance

| File | Source |
| --- | --- |
| [grants_paid_2017_2024.tsv](data/grants_paid_2017_2024.tsv) | The foundation's public IRS Form 990-PF returns. It combines an extraction of the grants paid sections with the 2021 return as read from XML. The 2024 program areas also come from XML. See [METHOD.md](METHOD.md) for the coverage of the other fields. |
| [payee_classification.tsv](data/payee_classification.tsv) | Both model readers' classes for each distinct filed name, the author's final class and reasons for rulings, and the organisation labels used in the figure. |
| [lookup_payees.tsv](data/lookup_payees.tsv) | Filed names sent to lookup and whether the foundation's grant list or an organisation's page established the identity. |
| [committed_list_media_grants_2017_2024.tsv](data/committed_list_media_grants_2017_2024.tsv) | Media grants dated within the window from the foundation's list of grants committed, marked “Updated 1 December, 2026”. Reproduces the comparison sentence on the figure. |
| [returns.tsv](data/returns.tsv) | IRS object IDs and public XML addresses, with totals computed from the grants table and a record of which filed total lines were checked. |
| [copy.json](data/copy.json) | Figure text templates and the original figure build time. |
| [grants_committed.tsv](data/committed/grants_committed.tsv) | All grants in the saved foundation list, with the purpose column omitted and website cells that contain an email address left blank. |
| [grantee_classification.tsv](data/committed/grantee_classification.tsv) | The two model readers' classes, final class, organisation labels and countries, and the author's reasons for rulings. |
| [SOURCE.tsv](data/committed/SOURCE.tsv) | The saved foundation CSV's name and address, its size, SHA-256 and update line. |
| [Committed copy.json](data/committed/copy.json) | Figure text templates and the original figure build time. |

[expected/](expected/) holds the reference tables, HTML, ledgers and checks
for the paid figure. [expected/committed/](expected/committed/) holds the
same files for the committed figure. In each number ledger the provenance
labels refer to the published inputs. The values and visible text match
the delivered figures.
The HTML loads the original fonts from embedded copies.
The foundation's purpose text is left out of the tables. Three reasons and
findings quote a few words of a grant's purpose as their basis.
[method/](method/) holds the reader brief, the findings and dispositions,
the page checks and changes from the previous versions. The PNGs are the
delivered images. Their SHA-256 values are in [figure/SHA256SUMS](figure/SHA256SUMS).

## Licence

The data, text and code are available under [CC BY 4.0](LICENSE). The
[fonts and their licence notices](fonts/FONTS.md) are under SIL OFL 1.1.
