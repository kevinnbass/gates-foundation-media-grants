# Six Gates Foundation grants to media organizations in its own words, one for storytelling "as a targeted advocacy tactic", one "to elevate the prominence of global health/development issues within the US news agenda"

![Six screenshots of the foundation's own grant pages, each with the purpose of the grant and a red underline that was added: The Guardian, The Moth, Project Syndicate, Upworthy, Public Radio International and The Economist Group](figure.png)

Each is a page of the Gates Foundation about one of its grants, saved December 7, 2026. The six were picked for their plain words out of 524 grants to media organizations. They are dated 2007 to 2026 and come to $11,506,420.

Kevin Bass posted this picture on X on [December 7, 2026](https://x.com/kevinnbass/status/2130149194673332262).

## What the record shows

1. **The Guardian**, August 2023, $4,300,000: "to continue operating The Guardian Global Development vertical and to continue its positive influence on priority audiences on key foundation strategic topics" ([the foundation's page](https://www.gatesfoundation.org/about/committed-grants/2023/08/inv-055778))
2. **The Moth**, April 2024, $2,000,000: "To use the power of storytelling and compelling personal narratives as a targeted advocacy tactic to create global health and development impact" ([the foundation's page](https://www.gatesfoundation.org/about/committed-grants/2024/04/inv-069777))
3. **Project Syndicate**, October 2019, $1,619,861: "to support Project Syndicate to commission expert commentary on global health and development issues" ([the foundation's page](https://www.gatesfoundation.org/about/committed-grants/2019/10/inv-010022))
4. **Upworthy (Cloud Tiger Media)**, November 2018, $688,998: "to help enable actors to use their voice and resources to scale new narratives about poverty by investing in the research and data necessary to identify narratives with demonstrated potential to change how Americans view poverty" ([the foundation's page](https://www.gatesfoundation.org/about/committed-grants/2018/11/opp1203372))
5. **Public Radio International**, October 2007, $2,497,561: "to elevate the prominence of global health/development issues within the US news agenda and to increase public understanding of the importance of global interdependency to the success of our lives, our nation, and our world" ([the foundation's page](https://www.gatesfoundation.org/about/committed-grants/2007/10/opp47921))
6. **The Economist Group**, June 2026, $400,000: "To help sustain and strengthen global health investment by producing data and insights which highlight the shared gains that this investment can deliver" ([the foundation's page](https://www.gatesfoundation.org/about/committed-grants/2026/06/inv-107181))

## What it does not show

- The usual purpose. It is a selection, made for the words, and not a sample.
- Words that the foundation marked. The red underlines were added.
- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.
- What anybody published, or who decided it. A grant record has the money and its stated purpose, nothing else.
- The foundation's own idea of who the media are. Which grantees count as media organizations, and in which class, is the author's classification ([every name with its class](../../data/committed/grantee_classification.tsv)).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- [quotes.tsv](quotes.tsv): the purposes word for word
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [the purposes of the 15 largest media grants](../GR3-fifteen-largest-grants-in-the-foundations-own-words/)

## Check it

From the top folder of the repository:

```sh
python3 -I reproduce_posted.py --verify-files --figure GQ1
python3 -I reproduce_posted.py --figure GQ1
```

The last line is `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md).
