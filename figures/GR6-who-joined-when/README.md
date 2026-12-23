# 89 of the 184 media organizations on the Gates Foundation's list have their first grant in 2016 or later, 17 of them in 2025 or 2026

![All 184 media organizations as names in columns, each under the year of its first grant from 1997 to 2026, the largest total first within a year. The years with the most new names are 2010 and 2016 with 14 each](figure.png)

The figure takes every media organization on the foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) and puts it under the year of its earliest grant. 95 first appear before 2016. The 89 that came later have $163,664,320 of the $574,119,441, 28.5%, and 48 of them have one grant only.

## What the record shows

New names by the year of their first grant, with the first three of each year by total committed:

| Year | New names | Among them |
| --- | ---: | --- |
| 1997 | 1 | PCI Media |
| 1998 | 2 | WETA (producer of PBS NewsHour), Washington News Council |
| 1999 | 2 | Cascade PBS (Crosscut), Worldwide Documentaries |
| 2000 | 3 | NPR, Little Voice Productions, FilmAid |
| 2001 | 3 | Moxie Firecracker Films, Real Change, Reporters Committee for Freedom of the Press |
| 2002 | 2 | National Press Foundation, International Women’s Media Foundation |
| 2003 | 3 | Education Writers Association, EdSource, GBH (WGBH) |
| 2004 | 4 | Public Radio International, Learning Matters, Films of Record |
| 2005 | 5 | International Center for Journalists, Education Week, Internews |
| 2006 | 3 | BBC Media Action, Radio KDNA (Northwest Communities Education Center), TVW |
| 2007 | 1 | Nonprofit Quarterly |
| 2008 | 5 | MTV Staying Alive Foundation, The WNET Group, Youth Today |
| 2009 | 3 | KCETLink, Minnesota Public Radio, DCTV |
| 2010 | 14 | NBCUniversal (NBC News), Participant, AllAfrica Foundation |
| 2011 | 7 | The Guardian, TED, EdSurge |
| 2012 | 8 | European Journalism Centre, Project Syndicate, Univision |
| 2013 | 5 | Shujaaz (Well Told Story), El País, New America Media |
| 2014 | 11 | The Moth, Solutions Journalism Network, Le Monde |
| 2015 | 13 | The Texas Tribune, BBC, Kurzgesagt – In a Nutshell |
| 2016 | 14 | Nation Media Group, The Conversation Africa, The 74 |
| 2017 | 11 | Girl Effect, The Telegraph, RAES |
| 2018 | 6 | Der Spiegel, Bhekisisa, Gram Vaani |
| 2019 | 7 | The Punch, The Bureau of Investigative Journalism, Center for Rural Strategies (The Daily Yonder) |
| 2020 | 6 | The Fuller Project, CNN, Roadtrip Nation |
| 2021 | 5 | Foreign Policy (The Slate Group), SMART (Radio Mewat), Wole Soyinka Centre for Investigative Journalism |
| 2022 | 5 | The Asahi Shimbun, The Economist Group, Sparknews |
| 2023 | 8 | Africa No Filter, Shega, Associated Press |
| 2024 | 10 | Willow Health Media, Polio 25, The Independent |
| 2025 | 9 | Semafor, Brut, DeFrontera Media |
| 2026 | 8 | Jeune Afrique, Three Frame Media, FLOW media company |

## What it does not show

- That the money began or went on. A first grant is the earliest date that the list has for an organization.
- The whole of 2026. The list ends on December 1.
- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.
- What anybody published, or who decided it. A grant record has the money and its stated purpose, nothing else.
- Grants to the broadcaster under the name BBC Media Action. That is the BBC's international development charity, a separate body.
- The foundation's own idea of who the media are. Which grantees count as media organizations, and in which class, is the author's classification ([every name with its class](../../data/committed/grantee_classification.tsv)).

All of it, and what cuts against the figure: [LIMITS.md](LIMITS.md).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- [claims.tsv](claims.tsv): sentences for use with the figure and what each rests on
- [sources.tsv](sources.tsv): each source with its address and SHA-256
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [which of them have a grant running in which year](../GR1-grants-running/)

## Check it

From the top folder of the repository:

```sh
python3 -I -B figures/GR6-who-joined-when/reproduce_figure.py --out out/gr6 --self-test
python3 -I -B figures/GR6-who-joined-when/build/check_claims.py
```

The last lines are `REPRODUCED` and `claims: PASS` with their number. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md). What was checked before it was published: [CHECKS.md](CHECKS.md).
