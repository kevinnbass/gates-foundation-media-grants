# The Gates Foundation has committed more to NPR than to any other news outlet: $26,085,165

![The ten news outlets with the most committed as bars, largest first: NPR $26,085,165, The Guardian $17,354,391, Education Week $16,567,777](figure.png)

The foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants), updated December 1, 2026, has grants to 97 news outlets. The ten with the most have $122,757,719 in 81 grants, dated 1999 to 2026.

Kevin Bass posted this picture on X on [December 7, 2026](https://x.com/kevinnbass/status/2130001566719430705).

## What the record shows

|  | News outlet | Committed | Grants | Years |
| ---: | --- | ---: | ---: | --- |
| 1 | NPR | $26,085,165 | 12 | 2000 to 2023 |
| 2 | The Guardian | $17,354,391 | 8 | 2011 to 2023 |
| 3 | Education Week | $16,567,777 | 16 | 2005 to 2026 |
| 4 | Cascade PBS (Crosscut) | $11,750,016 | 9 | 1999 to 2023 |
| 5 | Public Radio International | $10,216,674 | 6 | 2004 to 2016 |
| 6 | Nation Media Group | $8,791,496 | 4 | 2016 to 2025 |
| 7 | The Conversation Africa | $8,308,200 | 5 | 2016 to 2026 |
| 8 | The Telegraph | $8,283,179 | 3 | 2017 to 2025 |
| 9 | EdSource | $7,747,354 | 13 | 2003 to 2026 |
| 10 | Project Syndicate | $7,653,467 | 5 | 2012 to 2025 |

## What it does not show

- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.
- What anybody published, or who decided it. A grant record has the money and its stated purpose, nothing else.
- News in every case. The largest single grant in the ten, $9,985,021 to Cascade Public Media in December 1999, is "to support a public television's conversion to digital broadcasting".
- The largest sum for media of any kind. That is BBC Media Action's, the BBC's international development charity and a separate body from the broadcaster. It counts as another media producer here.
- The foundation's own idea of who the media are. Which grantees count as media organizations, and in which class, is the author's classification ([every name with its class](../../data/committed/grantee_classification.tsv)).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- [quotes.tsv](quotes.tsv): the purposes word for word
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [what the grants to NPR, CNN and Semafor are for](../../figures/what_the_grants_to_cnn_npr_and_semafor_are_for/)

## Check it

From the top folder of the repository:

```sh
python3 -I reproduce_posted.py --verify-files --figure GO1
python3 -I reproduce_posted.py --figure GO1
```

The last line is `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md).
