# Two thirds of what the Gates Foundation committed to news outlets and journalism organizations, $257,979,267 of $383,241,242, is filed under "Global Policy and Advocacy"

![Left the foundation's divisions as blocks sized by dollars, "Global Policy and Advocacy" by far the largest with 67.3%. Right the organizations under it, NPR first with $24,794,165](figure.png)

The foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) files each grant under a division. For news outlets and journalism organizations, 396 grants to 132 of them, one division has 67.3% of the dollars. On the whole list the same division has 4.6%, $4,845,065,357 of $105,742,498,514. A grant filed under several divisions is divided equally among them.

Kevin Bass posted this picture on X on [December 7, 2026](https://x.com/kevinnbass/status/2130156838993776645).

## What the record shows

By division, for news outlets and journalism organizations:

| Division as the list prints it | Committed |
| --- | ---: |
| Global Policy and Advocacy | $257,979,267 |
| U.S. Program | $57,651,852 |
| Gender Equality | $17,191,116 |
| Executive | $13,948,271 |
| Global Health | $13,707,069 |
| Global Growth & Opportunity | $11,643,490 |
| Africa & India Offices | $5,498,965 |
| Global Development | $5,185,634 |
| Communications | $435,578 |

The first ten news outlets under "Global Policy and Advocacy":

| News outlet | Filed there |
| --- | ---: |
| NPR | $24,794,165 |
| The Guardian | $17,204,391 |
| Public Radio International | $10,216,674 |
| The Telegraph | $8,283,179 |
| The Conversation Africa | $8,096,025 |
| Project Syndicate | $7,653,467 |
| Le Monde | $7,338,232 |
| Univision | $5,924,043 |
| El País | $5,855,466 |
| Der Spiegel | $5,437,294 |

## What it does not show

- What a grant is for. A division is where the list files a grant, and it files old grants under today's divisions.
- That these outlets were asked to advocate. The word is the name of the division.
- Other media producers, the third class. 27.3% of theirs is filed there, and 54.0% with all three classes together.
- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.
- What anybody published, or who decided it. A grant record has the money and its stated purpose, nothing else.
- The foundation's own idea of who the media are. Which grantees count as media organizations, and in which class, is the author's classification ([every name with its class](../../data/committed/grantee_classification.tsv)).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [that division on the whole list](../../figures/gates_division_for_policy_and_advocacy/)

## Check it

From the top folder of the repository:

```sh
python3 -I reproduce_posted.py --verify-files --figure GR2
python3 -I reproduce_posted.py --figure GR2
```

The last line is `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md).
