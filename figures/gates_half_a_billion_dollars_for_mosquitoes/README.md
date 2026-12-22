# The Gates Foundation committed $501 million in 161 grants that name mosquitoes

![One large number, $501 million, over a line that most of it is to fight them and some to release a special kind](CARD.png)

The Gates Foundation's own list has 161 grants whose purpose names mosquitoes, together $500,879,053, 2006 to 2026. Many of them name malaria as well.

One of them, $8,290,508 to Monash University in Australia, is "to accelerate the release of Wolbachia introgressed mosquitos to combat the spread of dengue, Zika, and Chikungunya in regions of the Americas that are battling these diseases". Wolbachia is a bacterium. Mosquitoes that carry it do not pass the dengue virus on so easily.

It is not the only one. $5,652,657 were committed to Imperial College London "to fund the trial release and monitoring of self-limited GM mosquitoes", and more grants are for trials in the field with mosquitoes of this kind.

| Committed | Sum | Grantee | Purpose on the list |
| --- | ---: | --- | --- |
| 2025-07 | $76,819,627 | Imperial College London | to progress mosquito biocontrol product development to field trials |
| 2016-05 | $75,000,000 | Innovative Vector Control Consortium (IVCC) | to preserve and expand gains against malaria by developing new products that stop transmission of the parasites from mosquitoes to humans |
| 2010-10 | $59,194,009 | Innovative Vector Control Consortium (IVCC) | to support the Product Development Partnership to eliminate transmission of mosquito-borne pathogens through improved insect vector control with innovative products |
| 2025-10 | $23,030,048 | Foundation for the National Institutes of Health (FNIH) | to provide independent guidance, technical assistance, and capacity building to enable responsible research on mosquito biological control. |
| 2022-03 | $18,320,237 | Flyttr Limited | to trial self-limited mosquito technology for malaria elimination |
| 2025-10 | $16,799,734 | Flyttr Limited | to conduct field trials to measure the impact of a biocontrol approach on mosquito populations and malaria transmission |
| 2023-09 | $15,287,967 | Imperial College London | to develop and conduct laboratory testing of mosquito gene drives for malaria control |
| 2019-07 | $14,994,210 | Westham CO | to develop a product that represents a completely novel vector control tool that can be used to protect communities by enabling the use of insecticides not previously usable because of the way the insecticide is offered to the mosquito |
| 2019-11 | $13,854,455 | Wellcome Sanger Institute | to support the establishment of a working system for genomic surveillance of Plasmodium parasites and Anopheles mosquitoes that will overcome critical knowledge gaps and inform key decisions in malaria control. |
| 2026-11 | $13,414,962 | Flyttr Limited | To test a novel mosquito-based malaria intervention for malaria elimination in Central American transmission contexts |
| 2024-08 | $12,259,854 | Flyttr Limited | To support Oxitec’s capacity to deliver WRT solutions at scale to meet global demand at a price-point that is cost-effective for control of dengue and mosquito-borne diseases in low- and middle-income countries |
| 2016-11 | $8,290,508 | Monash University | to accelerate the release of Wolbachia introgressed mosquitos to combat the spread of dengue, Zika, and Chikungunya in regions of the Americas that are battling these diseases |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): every one of the grants, the table above shows the twelve largest
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
- **What it does not show:** how many people did not fall ill because of it. See [LIMITS.md](LIMITS.md).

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
