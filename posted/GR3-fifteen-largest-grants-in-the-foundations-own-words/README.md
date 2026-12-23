# The 15 largest Gates Foundation grants to media organizations come to $113,779,977. The largest is "to shape demand and social norms and improve family health practices in Bihar", India

![Fifteen rows, one a grant, largest first, each with the organization, the date, the dollars and its purpose in the foundation's words, a few of them in red. First is BBC Media Action, December 2010, $27,637,483](figure.png)

The foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) has 524 grants to 184 media organizations. The 15 largest have 19.8% of the dollars. 3 are for news outlets, 3 for journalism organizations and 9 for other media producers.

Kevin Bass posted this picture on X on [December 7, 2026](https://x.com/kevinnbass/status/2130159104421228731).

## What the record shows

|  | Organization | Date | Committed | Purpose as the list prints it |
| ---: | --- | --- | ---: | --- |
| 1 | BBC Media Action (not the BBC) | December 2010 | $27,637,483 | "to shape demand and social norms and improve family health practices in Bihar, through an integrated and sustainable communication strategy, empowering those who currently lack the information to make informed decisions about their health" |
| 2 | Cascade PBS (Crosscut) | December 1999 | $9,985,021 | "to support a public television's conversion to digital broadcasting" |
| 3 | Shujaaz (Well Told Story) | November 2013 | $7,870,569 | "to support a trans-media campaign in Kenya and Tanzania promoting public health and agribusiness" |
| 4 | BBC Media Action (not the BBC) | November 2025 | $7,499,998 | "To advance public health and improve the well-being of women, girls, and families in Northern Nigeria facing limited access to healthcare due to poverty, by expanding access to information on voluntary family planning." |
| 5 | BBC Media Action (not the BBC) | November 2006 | $6,392,782 | "to prevent HIV/AIDS transmission in high prevalence districts of four Indian states by using mass media to promote condom use" |
| 6 | International Center for Journalists | November 2014 | $6,207,491 | "to boost African news media organizations to deliver high-quality health and development news that engages their audiences and leads to healthier behavior and better policies" |
| 7 | MTV Staying Alive Foundation | October 2023 | $6,044,969 | "To support the development of social norms that support positive health and livelihood outcomes for adolescent girls and young women." |
| 8 | GBH (WGBH) | April 2003 | $6,000,000 | "to produce a television series on global public health" |
| 9 | The Guardian | August 2011 | $5,686,494 | "to support an online micro-site focused on providing compelling, evidence-based content, discussion and debate on the Millennium Development Goals and related health and development themes" |
| 10 | European Journalism Centre | June 2019 | $5,571,747 | "to increase the capacity of the journalism community in Europe to report on global health and development issues" |
| 11 | TED | October 2020 | $5,000,000 | "to increase charitable giving to address global inequities by researching and overcoming barriers to large scale giving by ultra-high net worth donors." |
| 12 | Girl Effect | September 2026 | $4,999,900 | "To scale Girl Effect's youth-centered digital and multimedia programming to improve the health, education, and life outcomes of adolescent girls and young women in Kenya and Nigeria." |
| 13 | Shujaaz (Well Told Story) | November 2018 | $4,999,559 | "To be used to create a normative and behavior change campaign in Tanzania and Kenya to increase uptake of contraception among 15-24-year-old ..." |
| 14 | MTV Staying Alive Foundation | November 2016 | $4,989,573 | "to expand the MTV Shuga media campaign in Nigeria over the next 3 years, and shift the focus from HIV to include increased messaging on family planning and contraceptive use" |
| 15 | European Journalism Centre | November 2012 | $4,894,391 | "to support the Innovation in Development Reporting fund" |

## What it does not show

- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.
- What anybody published, or who decided it. A grant record has the money and its stated purpose, nothing else.
- What any of the campaigns changed.
- Grants to the broadcaster under the name BBC Media Action. That is the BBC's international development charity, a separate body.
- Words that the foundation marked. The red on the picture is the author's.
- The foundation's own idea of who the media are. Which grantees count as media organizations, and in which class, is the author's classification ([every name with its class](../../data/committed/grantee_classification.tsv)).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- [quotes.tsv](quotes.tsv): the purposes word for word
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [six grants on the foundation's own pages](../GQ1-six-grants-in-the-foundations-own-words/)

## Check it

From the top folder of the repository:

```sh
python3 -I reproduce_posted.py --verify-files --figure GR3
python3 -I reproduce_posted.py --figure GR3
```

The last line is `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md).
