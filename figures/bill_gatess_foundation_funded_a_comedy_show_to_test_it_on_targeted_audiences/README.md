# Bill Gates's foundation funded a comedy show to test it on "targeted audiences"

![Title: The comedy show was a test. Bill Gates's foundation funded it. Below, the purpose of the grant and one sentence from the summary of the study, key words on yellow. The full text is in ALT.txt.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

Stand Up Planet was a comedy show announced for TV in America and India in 2014, hosted by comedian Hasan Minhaj. The Gates Foundation committed $1,434,258 for it to KCETLink, a public broadcaster in California. [The grant](https://www.gatesfoundation.org/about/committed-grants/2012/10/opp1064842), October 2012, for 24 months, says what the show was for:

> to support Stand-Up Planet, a TV series to test the effectiveness of an entertainment format for improving awareness on global health and development issues among targeted audiences

## What the audience was told

[KCETLink's press release of April 9, 2014](https://www.pbssocal.org/press-room/comedy-goes-global-on-may-14-with-the-worldwide-premiere-of-stand-up-planet-an-original-documentary-presented-jointly-by-kcetlink-and-participant-medias-pivot) announced the show for May 14, 2014 on KCET, Link TV and the cable channel Pivot, and for NDTV Prime in India the same month:

> Can the universal power of comedy change the global conversation about poverty?

> STAND UP PLANET is equal parts reality TV, documentary journey and travelogue that brings viewers on a quest to find some of the best humor coming from far corners of the developing world.

> Our hope is that this documentary will spark conversation and inspire viewers to take action around this issue.

It names the funder, and so does [the release of April 14](https://www.pbssocal.org/press-room/kcetlinks-original-documentary-stand-up-planet-premieres-at-the-57th-annual-san-francisco-international-film-festival-on-april-28):

> STAND UP PLANET is funded by a grant from The Bill & Melinda Gates Foundation

The words test, experiment, study and evaluation are in neither of the two.

## The test

In 2017 the Journal of Communication published "Storytelling for Social Change: Leveraging Documentary and Comedy for Public Engagement in Global Poverty". Its summary, in [American University's archive](https://doi.org/10.57912/23895504):

> Stand Up Planet, a documentary about global development, was produced to evaluate the effects of a little-utilized nonfiction comedy narrative.

> Using a pretest–posttest experimental design, this study examines shifts in U.S. audience engagement with global poverty after watching Stand Up Planet, compared with a somber documentary, The End Game.

> Both documentaries increased awareness of global poverty, support for government aid, knowledge, and intended actions.

> However, Stand Up Planet produced significantly larger gains in awareness, knowledge, and actions; these effects were mediated by the narrative's relatability, positive emotions, and entertainment value.

The study has two authors. The press release names one of the two among the executive producers of the show.

[Every quotation with its address](tables/the_words.tsv).

## All grants to KCETLink on the list

By the foundation's list of December 15, 2026. [The table](tables/grants.tsv).

| Month | For how many months | Committed | Purpose, word for word |
| --- | ---: | ---: | --- |
| [2009-10](https://www.gatesfoundation.org/about/committed-grants/2009/10/opp1002978) | 25 | $1,547,311 | to support the development of a digital media hub that highlights progress in reducing hunger, poverty, and disease in developing nations |
| [2010-06](https://www.gatesfoundation.org/about/committed-grants/2010/06/opp1022451) | 17 | $539,134 | for general operating support |
| [2012-10](https://www.gatesfoundation.org/about/committed-grants/2012/10/opp1064842) | 24 | $1,434,258 | to support Stand-Up Planet, a TV series to test the effectiveness of an entertainment format for improving awareness on global health and development issues among targeted audiences |

## What speaks against a big reading

1. **The funder was no secret.** Both press releases name the foundation. The first one opens on the question if comedy can "change the global conversation about poverty", so the aim was no secret, either.
2. **To test what works is ordinary for a foundation,** and the result was published in a scholarly journal.
3. **The summary of the study doesn't name the foundation.** That its test is the one the grant speaks of is our reading: the grant says that the show is "to test the effectiveness of an entertainment format", the study says that the show "was produced to evaluate the effects".
4. **The people in the study aren't the TV audience.** They watched the show for the study.
5. **The somber documentary raised support for government aid, too.** The summary lists larger gains for the comedy on awareness, knowledge and actions, and not on support for aid.
6. **Awareness of poverty is a goal that many share.** The grant doesn't speak of support for government aid. The study measured it.
7. **No document here says what the host or the other comedians knew** about the test.
8. **It's old.** The grant is from 2012, the show from 2014.
9. **The targeted audiences may not be Americans.** The foundation's page on the grant gives the region served as Asia.
10. **Committed is not paid.**

## Check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved documents, `--papers FOLDER` finds every quotation in its document and counts the foundation's whole list again. [Addresses and file hashes](sources.tsv).
