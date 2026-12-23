# Since January 2025 the Gates Foundation has committed $58,129,020 to 51 media organizations in 64 grants

![Left three large numbers: $58,129,020, 51 media organizations, 64 grants. Right all 51 organizations by the year of the grant, largest first, BBC Media Action on top of 2025 with $7,499,998](two_panels.png)

The figure takes the grants dated January 2025 or later to media organizations on the foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants), updated December 1, 2026. 30 of the 64 are dated 2026, the latest in November 2026. 10 organizations have grants in both years.

Kevin Bass posted this picture on X on [December 7, 2026](https://x.com/kevinnbass/status/2130004860326285556).

## What the record shows

**2025**, the first ten of 32 organizations, $35,252,061 in 34 grants:

| Organization | Class | Committed |
| --- | --- | ---: |
| BBC Media Action | other media producer | $7,499,998 |
| Semafor | news outlet | $4,700,000 |
| Kurzgesagt – In a Nutshell | other media producer | $2,509,557 |
| The Telegraph | news outlet | $2,450,000 |
| Brut | news outlet | $2,228,586 |
| Bhekisisa | news outlet | $1,408,000 |
| DeFrontera Media | news outlet | $1,400,000 |
| Le Monde | news outlet | $1,200,649 |
| Devex | news outlet | $1,109,029 |
| Nation Media Group | news outlet | $1,050,000 |

**2026**, the first ten of 29 organizations, $22,876,959 in 30 grants:

| Organization | Class | Committed |
| --- | --- | ---: |
| Girl Effect | other media producer | $4,999,900 |
| The Moth | other media producer | $2,310,000 |
| TED | other media producer | $2,000,000 |
| Jeune Afrique | news outlet | $1,901,868 |
| Semafor | news outlet | $1,375,000 |
| MTV Staying Alive Foundation | other media producer | $1,149,983 |
| Shega | news outlet | $1,011,447 |
| The Independent | news outlet | $954,115 |
| Three Frame Media | other media producer | $754,600 |
| FLOW media company | other media producer | $688,962 |

## The list alone

![The 51 media organizations by the year of the grant, 2025 and 2026, with the dollars committed that year](list_panel.png)

## What it does not show

- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.
- What anybody published, or who decided it. A grant record has the money and its stated purpose, nothing else.
- That the pace rose or fell. 2026 ends on December 1 here, and a grant for years stands whole in its first year.
- Grants to the broadcaster under the name BBC Media Action. That is the BBC's international development charity, a separate body.
- The foundation's own idea of who the media are. Which grantees count as media organizations, and in which class, is the author's classification ([every name with its class](../../data/committed/grantee_classification.tsv)).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record_two_panels.tsv](record_two_panels.tsv): every string on the figure
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [all years](../GO3-media-grants-by-year/)

## Check it

From the top folder of the repository:

```sh
python3 -I reproduce_posted.py --verify-files --figure GS5
python3 -I reproduce_posted.py --figure GS5
```

The last line is `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md).
