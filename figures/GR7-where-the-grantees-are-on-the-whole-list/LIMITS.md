# What the figures measure

The Gates Foundation's [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) used here is the version marked updated December 1, 2026. It lists 42,796 grants dated March 1994 through December 2026. Amounts are nominal commitments. A grant can cover several years. This comparison uses the grantee and country printed on each grant. The list cannot locate actual spending, trace subsequent grants or contracts, or identify who benefited.

## Which dollars count for Africa?

The list includes the fields `REGION SERVED` and `GRANTEE COUNTRY`. Of the 9,042 grants with AFRICA in the first field, 6,199 list it alone and 2,843 list other regions too. I divided each commitment equally among all its listed regions, including GLOBAL when present. This is an estimate I made. The foundation does not give those fractions in the region field.

For example, look up INV-010387. The region field reads `AFRICA|AMERICA|ASIA|GLOBAL`. I counted a quarter of $1,285,210,000 for Africa. For INV-068491 and INV-058753 I counted the whole commitment. The grantee on all three is The Rotary Foundation of Rotary International, listed in Evanston, Illinois.

The percentages below use dollar amounts. The columns refer to the listed country of the grantee.

| Calculation | Grants | Amount counted | United States or Europe | Africa |
|---|---:|---:|---:|---:|
| All grants listing Africa, divided by region | 9,042 | $26,081,914,537.52 | 65.8% | 28.1% |
| Only those listing Africa alone | 6,199 | $19,396,305,367.00 | 58.4% | 36.5% |
| All grants listing Africa at their full value | 9,042 | $37,039,370,420.00 | 73.1% | 20.6% |
| Entire grant list, each commitment once | 42,796 | $105,742,498,514.00 | 83.2% | 7.6% |
| Earlier media selection, divided by region, Africa share only | 132 | $175,225,025.10 | 48.7% | 50.3% |

The rows overlap. Never add them. Counting the full value in each region would count some grants several times. In the second row the United States alone accounts for $8,138,320,855 and Africa for $7,087,496,232. The US and European share of commitments is lower on the Africa calculation than on the entire list.

How much of each group’s total did I count for Africa? Applying the same equal split to the full list, I counted $17,168,532,164.70 of the $87,996,539,768 committed to grantees listed in the United States or Europe (19.5%). For all other grantees, including those with no country listed, I counted $8,913,382,372.82 of $17,745,958,746 (50.2%). Each percentage uses all commitments to that group as its denominator. In [sensitivity.tsv](sensitivity.tsv), use the `us_europe` row for each of `equal_split` and `whole_list`. Subtract each amount from the corresponding `total` to get the other group. Use the unrounded amounts in `usd_exact`.

Count grants instead of dollars and the answer changes. Of the 9,042, 5,540 list grantees in the United States or Europe (61.3%) and 2,903 in Africa (32.1%). The earlier [media comparison](../../posted/GR4-region-served-four-regions/) used just 524 grants. Its figure for grantees outside Africa includes Australia and Qatar.

## The country field

The [country map](input/country_region_map.tsv) assigns all 130 nonblank country and territory labels. It extends the earlier map and flags the labels already used. These are geographic choices. For example, Cyprus is grouped in Europe, Türkiye in Asia and Puerto Rico in the Americas. The United States is a single country here. Canada, Mexico and other places in the Americas stay outside the US total. A GLOBAL service label can take a share of a grant but has no country group of its own.

The main comparison includes grants with no country in the denominator. Of the 84 grants with no country, four name Africa as a region served. They contribute $13,635,892 to the Africa estimate. Other listed countries exclude the unknowns. Removing Switzerland from both sides of the US and Europe share calculation gives 63.4% for that comparison. The file [sensitivity.tsv](sensitivity.tsv) also gives the result from removing it only from the numerator.

Use the name and country on the grant, even among related organizations. For example, on the Africa grants, “World Health Organization” appears under Switzerland, “World Health Organization Regional Office for Africa” under Congo and “World Health Organization Nigeria Country Office” under Nigeria. The ranking in [by_recipient.tsv](by_recipient.tsv) is by assigned dollars for each exact name and country within a calculation. It does not combine offices. Distinct grant IDs count separately.

Both the grantee table and the [country table](by_country.tsv) sort by unrounded dollars, highest first. The grantee table leaves blank names unranked. The country table leaves blank countries and countries with no grants in that calculation unranked. Among ranked rows, equal amounts get consecutive places. The grantee table breaks ties by name, then country, and the country table by country. The scripts compare the printed names character by character in Unicode order.

The rows on the picture are in descending order for the three listed groups. The bars use the same zero to 50% scale. The US and European bars are highlighted together. The share at the top uses the two unrounded amounts. Displayed numbers may differ from sums of rounded components.
