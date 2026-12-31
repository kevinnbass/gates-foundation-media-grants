# Gates committed $2.2 million to the AP, partly "to amplify" scientists and experts

![Title: Gates money for the AP "to amplify" scientists and experts. Below, the purpose of the grant in full, the words "to amplify the work of scientists and experts" on yellow. The full text is in ALT.txt.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

In December 2023 the Gates Foundation committed $2,152,723 to the Associated Press for 40 months. [The grant](https://www.gatesfoundation.org/about/committed-grants/2023/12/inv-004582) says what it is for:

> To deepen AP’s reporting on Africa, and to amplify the work of scientists and experts innovating in the areas of global health and development

Global health and development is the foundation's own field. AP is a news agency: newspapers, websites and stations print and send what it writes. [It says](https://www.ap.org/about/):

> Four billion people see AP journalism every day.

## What AP says about grants

[Its standards for work with outside groups](https://www.ap.org/about/our-standards-with-outside-groups/):

> A core partnership principle is that AP’s journalism will be independent.

> We will not accept any grant that requires pre-publication review of stories or attempts to influence coverage.

> We will favor grants with a clear purpose of advancing defined news goals or areas of coverage.

AP names the Gates Foundation among its "Current philanthropic supporters" on [its page about support](https://www.ap.org/about/supporting-ap/).

[Every quotation with its address](tables/the_words.tsv).

## All grants to the Associated Press on the list

By the foundation's list of December 15, 2026 it's the only one under this name. [The table](tables/grants.tsv).

| Month | For how many months | Committed | Purpose, word for word |
| --- | ---: | ---: | --- |
| [2023-12](https://www.gatesfoundation.org/about/committed-grants/2023/12/inv-004582) | 40 | $2,152,723 | To deepen AP’s reporting on Africa, and to amplify the work of scientists and experts innovating in the areas of global health and development |

## What speaks against a big reading

1. **The first purpose is reporting on Africa.** The grant doesn't say how the money is split between that and the second purpose.
2. **AP tells its readers.** It names the foundation as a supporter.
3. **AP's own rule is against influence.** It says that it takes no grant that attempts to influence coverage.
4. **"To amplify" is the foundation's word,** on the foundation's page. No document here has AP use it.
5. **The scientists and experts aren't named.** The grant doesn't say that they are people whom the foundation funds.
6. **It's one grant.** What share of AP's money it is isn't on this page.
7. **Committed is not paid.** The grant runs for 40 months.

## Check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved documents, `--papers FOLDER` finds every quotation in its document and counts the foundation's whole list again. [Addresses and file hashes](sources.tsv).
