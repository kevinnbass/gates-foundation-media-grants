# Nearly half of the $175,225,025 in Gates Foundation media grants to serve Africa is committed to grantees outside Africa

![Four regions as bars, each in two parts, to grantees in the region and outside it. Outside: Africa 49.7%, America 2.9%, Asia 89.4%, Europe 10.3%. Beside them the largest organizations of each part](figure.png)

The foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) says which region a grant is to serve and in which country the grantee is. The figure sets the two beside each other for 184 media organizations. 56 grants name several regions, they are divided equally among them.

Kevin Bass posted this picture on X on [December 7, 2026](https://x.com/kevinnbass/status/2130109157353357695).

## What the record shows

"In the region" goes by the country that the list prints for the grantee. For AMERICA it is the United States.

| Region that the grant is to serve | Committed | To grantees in it | To grantees outside it | Outside |
| --- | ---: | ---: | ---: | ---: |
| AFRICA | $175,225,025 | $88,127,255 | $87,097,770 | 49.7% |
| AMERICA | $163,492,455 | $158,700,179 | $4,792,275 | 2.9% |
| ASIA | $76,086,761 | $8,078,763 | $68,007,998 | 89.4% |
| EUROPE | $46,022,065 | $41,271,717 | $4,750,348 | 10.3% |

## What it does not show

- Where the money was spent. The country is the one the list prints for the grantee.
- The grants to serve the whole world, $113,107,348, and OCEANIA, $185,788. They are not drawn.
- The broadcaster BBC in Asia. Most of what is committed to grantees outside Asia there is BBC Media Action's, its international development charity and a separate body.
- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.
- The foundation's own idea of who the media are. Which grantees count as media organizations, and in which class, is the author's classification ([every name with its class](../../data/committed/grantee_classification.tsv)).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [the same question for the whole list](../../figures/GR7-where-the-grantees-are-on-the-whole-list/)

## Check it

From the top folder of the repository:

```sh
python3 -I reproduce_posted.py --verify-files --figure GR4
python3 -I reproduce_posted.py --figure GR4
```

The last line is `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md).
