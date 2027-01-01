# The Gates Foundation committed $393 million to the New Venture Fund in Washington

![One large number, $393 million, over a line on Arabella Advisors](CARD.png)

**A second card, one point only:**

![The Gates Foundation committed $393 million to a fund Arabella helped run](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

**A third card, three of the 109:**

![Money for scholarships, and money for the story about them](CARD_story_bank.png)

[That card in words](CARD_story_bank__ALT.txt). The three are INV-007872, INV-046755 and INV-010586 in [grants.tsv](tables/grants.tsv).

The Gates Foundation's own list has 109 grants to the New Venture Fund, a public charity in Washington, 2008 to 2024. Together they come to $392,767,249.

The fund's tax return for 2022 lists its largest contractors. Arabella Advisors, a consulting firm, had $33,114,389 for "ADMIN, OPERATIONS & MANAGEMENT SERVICES". The return says that the firm "PROVIDES ADMINISTRATIVE SERVICES TO NEW VENTURE FUND".

| Committed | Sum | Purpose on the list |
| --- | ---: | --- |
| 2019-09 | $70,045,524 | to advance the work of the global health and development community by providing targeted funding primarily to support policy, advocacy, and communications efforts |
| 2014-10 | $34,492,406 | to advance the work of the global development community by providing targeted funding to support global development policy, communications, and advocacy efforts |
| 2017-08 | $30,000,000 | to provide college scholarships to enable highly motivated, low-income DREAMers to graduate with career-ready degrees |
| 2020-11 | $25,000,000 | to support the further development and scaling of a leadership journey for mid-career women in global health |
| 2014-01 | $20,000,000 | to support a scholarship program that provides immigrant students with scholarships for quality, affordable college educations that lead to career-ready degrees |
| 2022-11 | $15,000,000 | to provide college scholarships to enable highly motivated, low-income DREAMers to graduate with career-ready degrees |
| 2014-05 | $12,750,300 | to support Common Core State Standards implementation |
| 2015-08 | $10,800,000 | to support the implementation of the Common Core Standards |
| 2011-06 | $9,068,833 | to advance the work of the global development community by providing targeted funding to support global development policy, communications, and advocacy efforts |
| 2008-07 | $8,257,381 | to provide small and timely grants to domestic and international projects that are focused on global health issues |
| 2016-08 | $7,900,010 | to support national communications work around Common Core, high-quality and aligned assessments, and ESSA implementation |
| 2017-09 | $7,900,000 | to monitor and protect high standards and launch effective communications and political strategies in support of successful ESSA implementation |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): every one of the grants, the table above shows the twelve largest
  - [arabella.tsv](tables/arabella.tsv): what the fund's tax return says of the firm
  - [words.tsv](tables/words.tsv): the words of the return
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
  - New Venture Fund, Form 990 for tax year 2022 as filed with the Internal Revenue Service, in a public copy of the agency's files: https://gt990datalake-rawdata.s3.amazonaws.com/EfileData/XmlFiles/202323149349302362_public.xml
- **What it does not show:** that money from the foundation went to Arabella. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
