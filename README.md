Draft. A third model reader re-read the list in both directions; not checked by a person, and not independently audited.

# Gates Foundation grants paid to media organisations, 2017 to 2024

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

## What counts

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

## Limits

The figure covers only the Bill & Melinda Gates Foundation and the tax years
shown. It excludes indirect payments, sponsorships and contracts. One
unidentified payee was left out. Only the stated program area is available
for some years. The grant counts and dollars for 2021 and 2024 were checked
against the total lines on those returns. The other six years came from an
extraction of the public filings. Earlier filings are outside this table.
The model readers' findings describe earlier tables. The changes that followed
were not re-read by another reader.

A grant record shows money and its stated purpose, not what an outlet published.

## Reproduce

```sh
python3 --version
python3 -I reproduce.py --verify-files
python3 -I reproduce.py
```

Use Python 3.10 or newer. The last command writes a new folder under `out/`.
It rebuilds the media grants, organisations, exclusions, facts, HTML and
figure ledgers. See [AGENTS.md](AGENTS.md) for the optional steps.

## Data provenance

| File | Source |
| --- | --- |
| [grants_paid_2017_2024.tsv](data/grants_paid_2017_2024.tsv) | The foundation's public IRS Form 990-PF returns. It combines an extraction of the grants paid sections with the 2021 return as read from XML. The 2024 program areas also come from XML. See [METHOD.md](METHOD.md) for the coverage of the other fields. |
| [payee_classification.tsv](data/payee_classification.tsv) | Both model readers' classes for each distinct filed name, the author's final class and reasons for rulings, and the organisation labels used in the figure. |
| [lookup_payees.tsv](data/lookup_payees.tsv) | Filed names sent to lookup and whether the foundation's grant list or an organisation's page established the identity. |
| [committed_list_media_grants_2017_2024.tsv](data/committed_list_media_grants_2017_2024.tsv) | Media grants dated within the window from the foundation's list of grants committed, marked “Updated 1 December, 2026”. Reproduces the comparison sentence on the figure. |
| [returns.tsv](data/returns.tsv) | IRS object IDs and public XML addresses, with totals computed from the grants table and a record of which filed total lines were checked. |
| [copy.json](data/copy.json) | Figure text templates and the original figure build time. |

[expected/](expected/) holds the reference tables, HTML, ledgers and checks
from the delivered figure. Two provenance labels in the number ledger now
refer to the published inputs. The values and visible text are unchanged.
The HTML loads the original fonts from embedded copies.
[method/](method/) holds the reader brief, the findings and dispositions,
the page checks and changes from the previous version. The figure PNG is the
delivered image. Its SHA-256 is in [figure/SHA256SUMS](figure/SHA256SUMS).

## Licence

The data, text and code are available under [CC BY 4.0](LICENSE). The
[fonts and their licence notices](fonts/FONTS.md) are under SIL OFL 1.1.
