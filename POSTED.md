# The figures as posted

Every figure of this repository that its author has posted on X: the post, its time, and the file in this repository that the posted
picture was made from. X re-encodes a picture when it is uploaded, so the bytes of a picture downloaded from X differ from the
file here; the SHA-256 is of the file in this repository. The same rows are in [posted.tsv](posted.tsv). The time of a post is
read from the number in its address.

| Posted (US Central) | Posted (UTC) | Post | Figure | File | SHA-256 of the file |
|---|---|---|---|---|---|
| Dec. 6, 2026, 10:54 AM CST | 2026-12-06T16:54:51Z | [2129620598431322219](https://x.com/kevinnbass/status/2129620598431322219) | Grants committed to media organisations, 1997 to 2026 | [figure/gates-media-1997-2026-committed.png](figure/gates-media-1997-2026-committed.png) | `f7a18c12514ba3090821c4af2b11c01bc78edb387df6db0a45eab6e266e5bd68` |
| Dec. 7, 2026, 12:08 PM CST | 2026-12-07T18:08:41Z | [2130001566719430705](https://x.com/kevinnbass/status/2130001566719430705) | The ten news outlets with the most committed | [posted/GO1-top-ten-news-outlets/figure.png](posted/GO1-top-ten-news-outlets/figure.png) | `d1d955c288af2e543aaf1f2e7bbefd9aea02931008b0916dc8a9575d7929c4dc` |
| Dec. 7, 2026, 12:16 PM CST | 2026-12-07T18:16:43Z | [2130003589401608280](https://x.com/kevinnbass/status/2130003589401608280) | Media grants by the year of the grant | [posted/GO3-media-grants-by-year/figure.png](posted/GO3-media-grants-by-year/figure.png) | `68e60b0b9d0b5d2bb09abfef7b1bc0a8654a758afae88dcbd8e58618cc3a92bb` |
| Dec. 7, 2026, 12:21 PM CST | 2026-12-07T18:21:46Z | [2130004860326285556](https://x.com/kevinnbass/status/2130004860326285556) | Committed to media organisations since January 2025 (two panels) | [posted/GS5-committed-since-january-2025/two_panels.png](posted/GS5-committed-since-january-2025/two_panels.png) | `5086b4f3fc8619218b7b14bc65c232f90a252aace171de8a2183af331cadb15d` |
| Dec. 7, 2026, 7:16 PM CST | 2026-12-08T01:16:13Z | [2130109157353357695](https://x.com/kevinnbass/status/2130109157353357695) | Media grants by the region each grant is labelled as serving | [posted/GR4-region-served-four-regions/figure.png](posted/GR4-region-served-four-regions/figure.png) | `c7dbadae4b96e5fdaf148db75a9503048ad3b9c35a68f9a732fb5a94c8d284aa` |
| Dec. 7, 2026, 9:55 PM CST | 2026-12-08T03:55:18Z | [2130149194673332262](https://x.com/kevinnbass/status/2130149194673332262) | Six of its media grants in the foundation's own words | [posted/GQ1-six-grants-in-the-foundations-own-words/figure.png](posted/GQ1-six-grants-in-the-foundations-own-words/figure.png) | `ee9b81949dff1254d0834618e4e70dcd4085852560bdf0a8edea626444fb430f` |
| Dec. 7, 2026, 10:25 PM CST | 2026-12-08T04:25:41Z | [2130156838993776645](https://x.com/kevinnbass/status/2130156838993776645) | Media grants filed under Global Policy and Advocacy | [posted/GR2-filed-under-global-policy-and-advocacy/figure.png](posted/GR2-filed-under-global-policy-and-advocacy/figure.png) | `8ffe734f48398ace1524cce40ea2b5ad9864171a4aedd232831ed0383f4f9645` |
| Dec. 7, 2026, 10:34 PM CST | 2026-12-08T04:34:41Z | [2130159104421228731](https://x.com/kevinnbass/status/2130159104421228731) | The fifteen largest grants to media in the foundation's own words | [posted/GR3-fifteen-largest-grants-in-the-foundations-own-words/figure.png](posted/GR3-fifteen-largest-grants-in-the-foundations-own-words/figure.png) | `b8a4bcbc1154015536afb83c3b9591036dfffe605b5b9c86b60e5afe0507d2fb` |

The first figure is one of the three that `reproduce.py` rebuilds (see [README.md](README.md), "Reproduce").

The seven figures under [posted/](posted/) are drawn from the foundation's list of committed grants and the
classification of its media grantees, both in [data/committed/](data/committed/); the list is published here with its purpose column
omitted. Two of the figures quote purposes as the foundation's list states them, and one of those also shows the foundation's own
pages for six of its media grants, a selection and not a sample. The table behind every mark of each figure, its build script and
directions for reproducing it are being added in the next commit.

A grant on the list is a commitment: the list does not show what was paid, and a grant record shows money and its stated purpose,
not what an organisation published. These figures are a draft: the counts were made by script and were not checked by a person.
