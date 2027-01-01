# Gates Foundation grants to media organisations

The author posted the committed figure shown first below.
A commitment is a promise that can be paid over several years.
A payment is what a tax return reports for one year.

This repository holds three figures from two sources: one of what the foundation's own list shows as committed, and two of what its tax returns
show as paid (2015 to 2024, and the earlier figure for 2017 to 2024). It also holds the figures drawn from the same list and posted on X
since, each with its tables and build script (see "Figures as posted" below).
What the grants to three newsrooms are for, in the list's own words: [CNN, NPR and Semafor](figures/what_the_grants_to_cnn_npr_and_semafor_are_for/).
Several pages are about the foundation's other grants and not media, each with a line in the list of figures: [the money for the CDC, the NIH, the FDA and their foundations](figures/gates_money_for_the_cdc_nih_and_fda/),
[who the $5.1 billion in K-12 education grants names](figures/gates-k12-5-billion-who-the-grants-name/) and
[Washington, D.C. beside all of Asia](figures/washington_more_than_asia/).

## For a chatbot or an agent

**Who in my town got money from the Gates Foundation?** [Every American grant by state and city](figures/every_gates_foundation_grant_by_state_and_city/), one small file a state.

[llms.txt](llms.txt) says what each table holds and gives its raw address. Two small tables can be read whole: the
[524 media grants on the foundation's list](expected/committed/media_grants.tsv) and the [184 media organisations with their totals](expected/committed/organisations.tsv).
The whole list of 42,796 grants is [one 7.6 MB table](data/committed/grants_committed.tsv). The committed tables hold no purpose text.

## Grants committed to media organisations, 1997 to 2026

[Open the committed figure](figure/gates-media-1997-2026-committed.png)

<!-- committed figure summary -->
The Bill & Melinda Gates Foundation's own list shows $574,119,441 committed to 184 media organisations in 524 grants, from 1997 to 1 December 2026.

- News outlets received commitments of $283,211,292 in 284 grants to 97 organisations.
- Journalism organisations received commitments of $100,029,950 in 112 grants to 35 organisations.
- Other media producers received commitments of $190,878,199 in 128 grants to 52 organisations.

These grants were 0.54% of the $105.7 billion on the list. The largest recipient was BBC Media Action, at $64,067,645.
<!-- end committed figure summary -->

![Grants committed to media organisations, 1997 to 2026](figure/gates-media-1997-2026-committed.png)

### What counts

The figure counts every grant on the foundation's list to an organisation
classed as a news outlet, a journalism organisation or another media producer.
It counts grants to a qualifying organisation regardless of their purpose.
Several listed names can belong to the same organisation. BBC Media Action
and the BBC appear separately.

The rule leaves out universities, research bodies, think tanks, charities and
advocacy groups that use media in their work. It also leaves out education
providers, makers of instructional video or school software and games,
book and reference publishers, film festivals, fiscal sponsors and funders
of other people's films, and firms that make content or campaigns for clients.
Borderline cases are left out. The author ruled to count TED and Africa No Filter.

### Limits

The foundation's list is marked “Updated 1 December, 2026”. The last year runs to
that date. The figure excludes money that reached an outlet through another
recipient, sponsorships and contracts. It also excludes 3 grants
worth $1,347,648 that name no grantee. The chart uses one country per
organisation. The source table retains the place listed for each grant.
The foundation replaces its list over time. No person checked the figure.

## Grants paid to media organisations, 2015 to 2024

[Open the ten-year figure](figure/gates-media-2015-2024-paid.png)

<!-- ten-year figure summary -->
The Bill & Melinda Gates Foundation reported paying $304,834,836 to 120 media organisations in 540 grants in tax years 2015 to 2024.

- News outlets received $155,120,064 in 300 grants to 68 organisations.
- Journalism organisations received $52,968,537 in 108 grants to 20 organisations.
- Other media producers received $96,746,235 in 132 grants to 32 organisations.

These grants were 0.60% of the $51.0 billion recorded on the returns. The largest recipient was BBC Media Action, at $27,571,251.
The foundation's own list reports $305 million committed to media organisations over the same years.
<!-- end ten-year figure summary -->

![Grants paid to media organisations, 2015 to 2024](figure/gates-media-2015-2024-paid.png)

### What counts

The figure counts direct payments reported on the foundation's returns to
news outlets, journalism organisations and other producers of media for the
public. It uses the same recipient rule as the eight-year figure below.
Except for employee matching gifts, all grants to a qualifying recipient
count. Several filed payee names can belong to one organisation.

### Employee matching gifts are not counted

The 2015 and 2016 returns list 3,033 employee matching gifts
separately. From 2017, the returns report them as lump sums paid to giving
platforms in 3 or 4 rows a year. The figure leaves out
56 itemised gifts worth $197,880 to 34 media
organisations. For 24 of these organisations, matching gifts were
their only payments on the returns. Counting the itemised gifts would put
organisations on the figure by a rule that the other eight years' returns
cannot support. The [excluded rows](data/paid_2015_2024/employee_matching_gifts_not_counted.tsv)
are published separately.

### Limits

The figure covers one foundation and the tax years shown. It excludes money
an outlet received through another payee, sponsorships and contracts. The
returns give a program area. They do not describe the funded work in detail.
The table after the third reader's findings and the matching gift step was
not re-read. No person checked the figure.

## Grants paid to media organisations, 2017 to 2024

[Open the figure](figure/gates-media-2017-2024-paid.png)

<!-- figure summary -->
The Bill & Melinda Gates Foundation reported paying $237,995,284 to 107 media organisations in 434 grants in tax years 2017 to 2024.

- News outlets received $124,578,441 in 247 grants to 64 organisations.
- Journalism organisations received $41,036,262 in 86 grants to 18 organisations.
- Other media producers received $72,380,581 in 101 grants to 25 organisations.

These grants were 0.55% of the $42.9 billion recorded on the returns. The largest recipient was BBC Media Action, at $15,013,491.
The foundation's own list reports $240 million committed to media organisations over the same years.
<!-- end figure summary -->

![The figure: grants paid to media organisations, 2017 to 2024](figure/gates-media-2017-2024-paid.png)

This was the first paid figure published here. The ten-year figure above contains its table, grant for grant.

### Corrected on 6 December 2026

The first published figure said that for 2020 to 2024, 63% of media dollars with a program area were filed under Public Awareness and Analysis.
Program areas for 2020, 2022 and 2023 came from a second extraction and differed from the returns in 4,807 rows.
The returns give a program area in all eight years, and the corrected share for 2017 to 2024 is 52% (the earlier image is in the repository's history, commits `5dc8d73` to `45bff74`).

### What counts

The figure counts grants the foundation reported as paid directly to a news
outlet, a journalism organisation or another producer of media for the public.
For a qualifying organisation, all its grants count. Filed payee names that
refer to the same operation or its dedicated fund can share a label. Each
organisation has one country label. BBC Media Action and the BBC appear
separately.

The rule leaves out universities, research bodies, think tanks, charities and
advocacy groups that use media in their work, education providers, makers of
instructional video, school software and games, book and reference publishers,
film festivals, fiscal sponsors and funders of other people's films, and
firms that make campaigns or content for clients. Borderline cases are left
out. The author ruled to count TED and Africa No Filter. Africa No Filter
appears in the foundation's commitment list and has no row in the paid media
grant table.

### Limits

The figure covers only the Bill & Melinda Gates Foundation and the tax years
shown. It excludes indirect payments, sponsorships and contracts. One
unidentified payee was left out. The returns give a program area for each
grant. All 31,917 rows come from the returns themselves. Each year's
grants add to the return's own total line. Earlier filings are outside this table.
The model readers' findings describe earlier tables. The changes that followed
were not re-read by another reader.

A grant record shows money and its stated purpose, not what an outlet published.

## How the tables were read and checked

The readers and checkers were language models. Two model readers, working apart, classed every name: each grantee on the
foundation's list and each payee on the tax returns. Their disagreements, and the names a reader put in a media class, were ruled
on one by one; the classification tables give each ruling and its reason. A third model reader then re-read each table in both
directions: the names counted and, among the names left out, selected groups including a random sample. Its findings and what was
done with each are under [method/](method/). The changes made after the third reading were not read again. The counts were made by
script. No person checked the figures in this repository or their data, and no independent party audited them.
[METHOD.md](METHOD.md) gives the counts at each step.

## Figures made for posts

Each folder under `figures/` holds one figure as built, the table of every string and mark drawn on it, the tables behind it, the build scripts and directions to rebuild it. A figure keeps its folder when it is posted. Counted and compared by script; not checked by a person.

| Figure | Folder |
|---|---|
| **WHO and its partners pulled a strain from the polio vaccine, and paralysis cases rose tenfold** In April 2016 the World Health Organization and its partners had 155 countries and territories take one strain out of the polio vaccine within two weeks, with half of the backup doses they needed; from then to May 2024 mutated forms of that strain paralyzed 3,393 people, and the program's own report calls the switch a failure. Cases by year and by country, and what the board's minutes say. What speaks against a big reading: the report names the missing shots as one of ten further factors and not as the main cause, the old drops paralyzed children as well, and more than 20 million people walk because of the program. | [figures/who_pulled_a_strain_from_the_polio_vaccine_and_paralysis_cases_rose_tenfold/](figures/who_pulled_a_strain_from_the_polio_vaccine_and_paralysis_cases_rose_tenfold/) |
| **In 2021 Gates Foundation grants that name climate had $141 million and grants that name AI $3 million. In 2026 it is $66 million and $413 million** In 2021 the Gates Foundation committed $141 million to grants whose purpose names climate and $3 million to grants that name AI; in 2026 it is $66 million and $413 million. Every year from 2015 to 2026 by dollars and by number, every grant behind it, and a second count with more climate words. What speaks against a big reading: it counts words; climate money rose again in 2025; in November 2025 the foundation announced $1.4 billion for farmers against extreme weather; most of the AI money is for health, farming and schools, and one purpose of 498 names the risks of AI. | [figures/gates_grants_that_name_climate_and_grants_that_name_ai/](figures/gates_grants_that_name_climate_and_grants_that_name_ai/) |
| **Bill Gates's goal for 2025 was 80 percent ready for college. In math, 33 percent of the class of 2024 were.** In 2009 Bill Gates wrote that 80 percent of America's students should finish high school fully ready for college by 2025. In 2009 it was 40 percent in math and 38 percent in reading. On the Nation's Report Card 33 percent of the class of 2024 were ready in math and 35 percent in reading. With it 19 school programs of his foundation, each with what the studies say, marked by two readers. Against it: the goal was for the whole nation, a test doesn't show what his money did, at least ten of the 19 worked or worked in part, and New York City's small high schools raised graduation. | [figures/bill_gatess_goal_for_2025_was_80_percent_ready_for_college_in_math_33_were/](figures/bill_gatess_goal_for_2025_was_80_percent_ready_for_college_in_math_33_were/) |
| **34 of 52 bodies that could judge Bill Gates have had grants from his foundation** 52 bodies that could judge Bill Gates's work, each looked up in his foundation's own list of grants: health agencies, schools of public health, think tanks, newsrooms, charity raters, journals. 34 have had a grant, 7 of them through a university, a parent company or a publisher, 15 have none. Against it: the list of 52 is ours, most have no duty to judge a foundation, a grant is no verdict, and some judged him hard anyway. | [figures/34_of_52_bodies_that_could_judge_bill_gates_have_his_grants/](figures/34_of_52_bodies_that_could_judge_bill_gates_have_his_grants/) |
| **On the WHO's 2025 donor list, Bill Gates's foundation is ahead of every country: $321.7 million, Germany $141.0 million** The World Health Organization's own list of the voluntary money in its main fund for 2025, largest first: the Gates Foundation $321.7 million, ahead of every country, Germany $141.0 million. With members' dues Germany comes to about $178 million. On the page, too: 41 world health bodies on three official lists, 32 of them with Gates money. Against it: in 2022, 2023 and 2024 the United States was ahead, only countries vote at the WHO, and governments give far more to the Global Fund. | [figures/bill_gatess_foundation_tops_the_who_donor_list_of_2025_ahead_of_every_country/](figures/bill_gatess_foundation_tops_the_who_donor_list_of_2025_ahead_of_every_country/) |
| **Bill Gates's foundation funded a comedy show to test it on "targeted audiences"** A grant of $1.4 million for the comedy show Stand Up Planet, its purpose word for word, and the study that tested it. Against it: the foundation was named as the funder, and the grant's region is Asia. | [figures/bill_gatess_foundation_funded_a_comedy_show_to_test_it_on_targeted_audiences/](figures/bill_gatess_foundation_funded_a_comedy_show_to_test_it_on_targeted_audiences/) |
| **Gates committed $2.2 million to the AP, partly "to amplify" scientists and experts** A grant of $2.2 million to the Associated Press with its purpose in full. Against it: the first part is for reporting on Africa, and the agency names the foundation as a supporter. | [figures/gates_committed_2_2_million_to_the_ap_partly_to_amplify_scientists_and_experts/](figures/gates_committed_2_2_million_to_the_ap_partly_to_amplify_scientists_and_experts/) |
| **Bill Gates's foundation committed $71 million to a birth control microchip.** The Gates Foundation's list has three grants for one device, $70,951,403 together: a microchip under the skin that gives off a birth control hormone and that the woman turns on and off herself, by remote. Around 2012 Bill Gates and his colleagues asked an MIT professor if such birth control was feasible. On October 30, 2026 the company that owns the chip wrote that it has not been approved or cleared for clinical investigation in humans, and in the same release it named weight-loss drugs among possible next uses. The page has the grants with their purpose word for word, how the committed money grew in five steps, what was paid year by year, the license and the company's own words. A second card shows the $57,705,301 that the foundation paid from 2015 to 2025, one bar a year, and a third the lines of Smithsonian magazine on the remote. What speaks against a big reading: the woman has the control; MIT researchers invented the chip, not Gates; an older version was in seven women with a bone drug; the company is still preparing its request to the FDA; committed is not paid, at least $59.2 million was; weight loss is only being explored, beside diabetes, Parkinson's and others, and the birth control work goes on. | [figures/bill_gatess_foundation_committed_71_million_to_a_birth_control_microchip/](figures/bill_gatess_foundation_committed_71_million_to_a_birth_control_microchip/) |
| **Every Gates Foundation grant in America, by state and city** All 30,890 grants on the foundation's list to organizations in the United States, $60.4 billion committed, one small file a state, for a chatbot or a reader who asks: who in my town got money? | [figures/every_gates_foundation_grant_by_state_and_city/](figures/every_gates_foundation_grant_by_state_and_city/) |
| **Bill Gates's foundation has committed $105.7 billion, from vaccines to cows** The Gates Foundation's own list has 42,796 grants with $105.7 billion committed since 1994. Twelve subjects that the stated purposes name, each with its grants and dollars: vaccines $19.3 billion, polio $9.6 billion, malaria $9.1 billion, HIV and AIDS $9.0 billion, schools $3.7 billion, down to cows and cattle ($273 million), toilets ($190 million) and homelessness ($112 million). Against it: the twelve are picked and not the largest, a grant that names two of them is counted in both bars, and committed is not the same as paid. | [figures/gates_foundation_105_billion_from_vaccines_to_cows/](figures/gates_foundation_105_billion_from_vaccines_to_cows/) |
| **Gates grants back "progressive" ideas and pitch foreign aid to "conservatives"** In the Gates Foundation's own list of 42,864 grants, progressive describes the people or ideas that the money supports in three grants ($1,900,561, from 2005 to 2014), and conservative describes an audience to be won for foreign aid in four ($2,794,466, from 2022 to 2025). With all seven purposes, whole. Against it: the American Enterprise Institute, a conservative think tank, has 22 grants for $10,644,559; the Center for American Progress got 17 more grants after 2014, without the word. | [figures/gates_grants_back_progressive_ideas_and_pitch_foreign_aid_to_conservatives/](figures/gates_grants_back_progressive_ideas_and_pitch_foreign_aid_to_conservatives/) |
| **Bill Gates's foundation funded "an authentic, alternate teacher voice"** In November 2010 the Gates Foundation committed $160,950 for Educators 4 Excellence, in its words a project to build an authentic, alternate teacher voice. The group, Educators for Excellence, got 13 more grants, $15,178,645 in all. In 2013 Education Week called its teachers influential in encouraging Los Angeles and New York City officials to work test scores into evaluation policies. Against it: teachers founded the group; Gates's foundation gave to the charities of the two big teachers' unions, too, $20,417,309 in 18 grants; Education Week gets Gates money, too; another group with Gates money came out against leaning heavily on test scores; the grant doesn't say what the voice is an alternate to; the sums are committed, not paid. | [figures/bill_gatess_foundation_funded_an_authentic_alternate_teacher_voice/](figures/bill_gatess_foundation_funded_an_authentic_alternate_teacher_voice/) |
| **Bill Gates's Common Core campaign: "leveraging the voices" of military families** The Gates Foundation committed $1,711,205 in four grants (2011, 2013, 2015, 2017) to two groups for military families, two of them for a Common Core campaign by leveraging the voices and actions of the group's military network. The first three name the Common Core, the last one doesn't. Against it: military families move six to nine times in a child's school years, and common standards would make that easier; the coalition said in public in December 2013 that it was teaming with the Gates Foundation; leverage is grant language, 356 grants on the list have the word; the label in the tax return is a category with 261 payments; the sums are committed, not paid. | [figures/bill_gatess_common_core_campaign_leveraging_the_voices_of_military_families/](figures/bill_gatess_common_core_campaign_leveraging_the_voices_of_military_families/) |
| **A Gates-funded study has a name for you: "Don't Tread on Me"** The Gates Foundation paid for a study of 2020 by Harmony Labs that sorts Americans into four groups; one, 30% of the people in it, is called Don't Tread on Me and is whiter, more likely to identify as Republican, more likely to go to church. With the lab's tips of 2024 on how to write for this group, for the climate group Earth Alliance (their kryptonite is compassion), all eight tips pages of that guide, and the four Gates grants to the lab, $12,957,659 promised. Against it: the left has its group, too, and every group has a kryptonite; Gates did not pay for the climate guide or the health work; the people measured agreed to it and are paid; the tips are hypotheses; the study itself doesn't ask anybody to change this group's mind. | [figures/a_gates_funded_study_has_a_name_for_you_dont_tread_on_me/](figures/a_gates_funded_study_has_a_name_for_you_dont_tread_on_me/) |
| **Gates-funded group: don't say "family planning" to religious conservatives** Hope Through Healing Hands, to which the Gates Foundation committed $2,060,214 in two grants, tested words on 1,000 conservative and religious Americans in January 2016 and advised that the terms family planning and international family planning should not be used among religious conservatives. With the marked passage, the four phrases and their shares, every quotation and both grants. Against it: Gates did not pay for the test of 2016 as far as the documents say, Capital for Good supported it; the chairman is Bill Frist, a former leader of the Senate's Republicans; US law keeps abortion out of the program; the report also asks for transparent language and found 63% support once the term was explained. | [figures/a_gates_funded_group_dont_say_family_planning_to_religious_conservatives/](figures/a_gates_funded_group_dont_say_family_planning_to_religious_conservatives/) |
| **Gates committed $10.1 million to "cultivate influencers" in U.S. agriculture** The Gates Foundation committed $10,126,499 in three grants (2018, 2022, 2025) to the Farm Journal Foundation in Washington to cultivate influencers in U.S. agriculture, and $17,130,967 in eight grants since 2013. The group takes farmers to members of Congress; its tax return for 2025 counts 25 farmers and 80 meetings in Washington and calls the Gates Foundation the primary funding partner for this work. Against it: the farmers ask for farm research, at universities and public laboratories, too, and they believe in it; Gates's logo is in the group's yearly report; other donors pay the group, too; the returns of four years print the same 25 and 80; the sums are committed, not paid; five of the eight grants don't say influencers. | [figures/gates_committed_10_million_to_cultivate_influencers_in_us_agriculture/](figures/gates_committed_10_million_to_cultivate_influencers_in_us_agriculture/) |
| **Gates's foundation funded malaria research. Then it funded the judge.** In October 2006 the Gates Foundation committed 2,157,830 dollars to the World Health Organization to ensure that the outcomes of malaria research it was funding are collated, assessed by international experts, and result in a WHO policy recommendation. Its own list has 13 grants for this treatment of babies from March 2004 to October 2006: 30,309,817 dollars in 11 grants to research groups and the U.S. Fund for UNICEF and 3,611,906 in two to WHO. WHO staff had helped to form the research partnership, which many people interviewed for a study of 2018 called a conflict of interest. Against it: WHO's experts decided, not the foundation; they saw promise in October 2006, said no in October 2007 after reports of severe skin reactions, and said yes with conditions in April 2009, when they had two more trials and an analysis that no longer counted the reactions as severe, and larger field studies had not reported such reactions; the treatment prevents about 30 percent of malaria cases in the first year of life; WHO joined the partnership by its own choice; the foundation rejected the criticism of WHO's malaria chief; the memo is known from The Seattle Times and is not known to name this treatment; no document says who paid for all six trials behind the 30 percent; committed is not the same as paid. | [figures/gates_foundation_funded_who_so_studies_result_in_a_who_policy_recommendation/](figures/gates_foundation_funded_who_so_studies_result_in_a_who_policy_recommendation/) |
| **Gates gave the WHO $5 billion, and $0 to its free account.** $4,990,632,594 to the World Health Organization's main fund from 2008 to 2025, and $0 in all 18 years to the account for the donations it can use most freely. What speaks against a big reading: almost all of that account came from governments, the United States shows $0 there, too, money for a set purpose is still money for health and mainly fought polio, and one gift of $50 million in 2012 was for "general operating support", listed first under two other health funds. | [figures/gates_gave_the_who_5_billion_and_its_free_account_shows_0/](figures/gates_gave_the_who_5_billion_and_its_free_account_shows_0/) |
| **Gates funded both groups behind a study. Education Week's story omits it.** Education Week's story of May 24, 2021 on a math study by TNTP and Zearn does not mention the Gates Foundation. Between July 2005 and that story the foundation committed $45,255,317 to TNTP, $9,143,383 to Zearn and $12,880,277 to Education Week, 29 grants and $67,278,977 in all. One of Zearn's grants, $250,783 of June 2020, was to extend its data and research capabilities. A story of October 19, 2022 on the foundation's plan for math links to the first and names all three ties. Against it: the policy, as it reads today, asks for a note only when a funder is mentioned or paid for the story, and neither is shown for the first one; $56,199,459 of the money was in 16 grants with a term that was over before May 2021; no grant names the study or the story; the first page links to a list of supporters in its footer; the first story names both groups and a curriculum company as co-sponsor; Education Week says that it alone controls its articles; both pages are read as they are online on December 30, 2026; committed is not paid. | [figures/gates_funded_both_groups_behind_a_study_education_weeks_story_omits_it/](figures/gates_funded_both_groups_behind_a_study_education_weeks_story_omits_it/) |
| **The Gates Foundation lists $106.2 million for Gates's old school** The Gates Foundation's list of December 15, 2026 has 18 commitments since June 1995 to Lakeside, the private school in Seattle that Bill Gates attended, together 106,242,022 dollars, 95 million of it in three: 40 million for a capital campaign in September 2005, 30 million for a capital campaign in October 2008, 25 million for a building in January 2023. The school has 899 students. In 2005 Gates said there that his foundation was trying to bring principles he valued at Lakeside to public schools; in 2009 he wrote that in most cases it fell short on readiness for college. Against it: the same list has 6.9 billion dollars under its two education topics, and over 2 billion had gone into grants for better high schools by 2009; he gave his reasons in public, aid, gratitude and leadership; Lakeside and a smaller sister school report aid for about 30% of their students, and Lakeside runs a summer program for public school children; New York's small schools raised graduation; the foundation published all of it; committed is not paid; the list includes earlier Gates family foundations. | [figures/gates_foundation_lists_106_million_for_gates_old_school/](figures/gates_foundation_lists_106_million_for_gates_old_school/) |
| **$23 with a subject attached for every $1 newsrooms could spend freely** 284 grants to 97 news outlets since 1998, $283 million: $245 million names a subject, $11 million is general support to spend as they like, and 19 big news names have $120 million and no general support at all. What speaks against a big reading: with every vague line counted as free money it is 13 to 1, general support is just as rare on the foundation's whole list, the list doesn't say who proposed a subject, and no line asks for a kind word. | [figures/gates_gave_newsrooms_23_dollars_with_a_subject_for_every_free_dollar/](figures/gates_gave_newsrooms_23_dollars_with_a_subject_for_every_free_dollar/) |
| **Bill Gates's foundation made more than 300 grants to influence American policy or opinion** More than 300 grants to influence American policy or opinion. By the Gates Foundation's own descriptions, 406 of the 42,864 grants on its list of December 15, 2026, $509,418,175 in all, are to influence, build support for or shape policy or public opinion in the United States. A second, stricter reading keeps 338 of them, $450,069,548; it leaves out 60 that only want to raise awareness or start a conversation and 8 doubtful ones. All 406 are listed, each with its words and its page. Among them: $21,983,068 to the ONE Campaign in 2007 on poverty as an issue in the presidential election, $7,900,000 to the New Venture Fund in 2017 for communications and political strategies on the federal school law, $2,700,000 to the Entertainment Industry Foundation for a new national narrative about education, and $100,000 to the Colorado Education Association Foundation for teacher buy-in for SB 191, a law that the union of that name had fought. What speaks against a big reading: it is less than half a percent of the money on the list, committed is not paid, such grants can be legal, and no description uses the word lobby, some grants only want to raise awareness, 40 grants aren't listed for America alone, a description doesn't say what came of a grant, the rule of the count is ours, and an AI model read the descriptions. | [figures/gates_foundation_more_than_300_grants_to_influence_american_policy_or_opinion/](figures/gates_foundation_more_than_300_grants_to_influence_american_policy_or_opinion/) |
| **It takes eight steps from Bill Gates's money to your kid's homework.** HOW IT WORKS, no. 1. The Gates Foundation committed $336,006,812 in 265 grants that name the Common Core. Forty of them, $72,628,605, are told as nine steps: a group in Washington to grow support, national groups of state officials, eight state education departments and an institute to help states start fast, the charities of two teachers' unions, an effort to reach churches, the national PTA, Education Week, Khan Academy, and, in the backlash, $2,000,000 for a think tank, in part to reduce opposition. Against it: 90 percent of that money came after most states had adopted; governors and state school chiefs led the work and every state decided for itself; a federal contest of $4 billion pushed the states; committed is not paid; the order of the steps is ours and some ran at the same time; many grants had other goals, too; no document shows that a union, the PTA or a newspaper changed anything for the money. | [figures/it_takes_eight_steps_from_bill_gatess_money_to_your_kids_homework/](figures/it_takes_eight_steps_from_bill_gatess_money_to_your_kids_homework/) |
| **Gates's foundation committed $106 million to a database for children's records** The Gates Foundation committed $106,027,523 in two grants to inBloom, a database for school records; the second, $18,694,189, is now listed as money for closing it down; on February 1, 2014 the same grant stood there as start-up money, $16,783,334. Its manual had entries for Pregnant, Homeless, Perpetrator, Probation officer and Removed by Child Protective Services. New York State signed the contract in October 2012; a deputy director of the foundation signed for the company. If it broke privacy law it would owe the state at most $1,000,000. New York told lawyers of parent groups that disclosure without individual parental consent was appropriate. Twelve parents sued and lost on February 5, 2014. 54 days later a clause in the state budget stopped the state, and inBloom closed. What speaks against a big reading: no document shows a real child marked Pregnant or Perpetrator; a test of December 2012 held names of some New York students, deleted around spring 2013, and names from Louisiana went in, too; the manual shows room and not a plan of New York, the state promised that data would not be sold and said that schools already collected it, a judge found the deal lawful, the contract partner was a company and not the foundation, the money is committed and not known to be paid, the plan was discussed in public, and the parents did not win alone. | [figures/gates_foundation_committed_106_million_to_a_database_for_childrens_records/](figures/gates_foundation_committed_106_million_to_a_database_for_childrens_records/) |
| **Gates-backed farmers in Nigeria grew more corn. More reported food insecurity.** The Gates Foundation helped to fund a farm program in Nigeria, run by the alliance AGRA. Evaluators whom the foundation paid compared its farmers with similar farmers in the same districts in a survey of 2020: corn growers in the program harvested 14 percent more on the same land, and farmers in the program were 19 percent more likely to have reported food insecurity, about 60 in 100 against 50 in 100. All 15 results for Nigeria, the words of the appendix and of the main report, the evaluators' second analysis of seven countries, and every Gates grant to AGRA, $216,023,650 of it committed since March 2022. What speaks against a big reading: one survey in a pandemic year, nobody measured before, no proof of a cause for the food or for the corn; in the second analysis corn farmers who planted improved seed had 1.91 more months of enough food, which the evaluators say does not reflect the program's impact; corn counted among corn growers, none from Niger state, and food among all surveyed farmers; no clear difference on food in Ghana and Burkina Faso; bigger harvests in Ethiopia too; other donors funded AGRA; a survey that AGRA itself took; a later evaluation was not read. | [figures/in_nigeria_gates_backed_farmers_grew_more_corn_than_neighbors_more_lacked_food/](figures/in_nigeria_gates_backed_farmers_grew_more_corn_than_neighbors_more_lacked_food/) |
| **Florida's law made room for Bill Gates's teacher plan. The plan failed.** Bill Gates's foundation paid the public schools of Tampa, in Hillsborough County, to try a new way of grading and paying teachers. Florida's 2011 law on grading teachers made an exception, and a Florida House analysis says that it enables Hillsborough County to continue implementing the Gates grant. The first draft asked for a grant of at least $75 million from a private foundation, and a Senate analysis calls the county eligible. The two versions of the law, all 434 Gates grants in Florida, who paid the $262.2 million by June 2016, and what the final study of 2018 found. What speaks against a big reading: the school board and the union helped to draw up the plan, both houses voted for the law, the law names neither Gates nor the county, Tampa kept its own version of two rules and was to show better progress than other districts, no document says who asked for the exception, and most teachers thought the grading fair. | [figures/floridas_law_made_room_for_bill_gatess_teacher_plan_the_plan_failed/](figures/floridas_law_made_room_for_bill_gatess_teacher_plan_the_plan_failed/) |
| **Bill Gates wrote his trust sold its oil. By 2025 it held $229 million.** In his climate book of 2021 Bill Gates wrote that the trust behind his foundation had divested its direct holdings in oil and gas companies in 2019. The trust's tax returns list $130.0 million of oil and gas stock at the end of 2019, $44.0 million a year later, $183.2 million at the end of 2024 and $229.6 million at the end of 2025, $174.5 million of it in Inpex of Japan. Every company and every year, the price of the Inpex share beside the stake, and who decides. What speaks against a big reading: he wrote direct holdings, his side said in 2021 that outside managers act on their own and Gates does not direct them, no paper says who chose the stocks, it is 0.26 percent of the trust, most of the $1.4 billion of 2013 was sold, part of the growth is price, the gain is for a charity, and others reported it before. | [figures/bill_gates_wrote_his_trust_sold_its_oil_by_2024_it_held_183_million/](figures/bill_gates_wrote_his_trust_sold_its_oil_by_2024_it_held_183_million/) |
| **Bill Gates's climate network put $11 million into election politics in 2024** Breakthrough Energy Action, a nonprofit in the climate network that Bill Gates founded, reported $11,135,000 of political campaign spending on its tax return for 2024, all of it grants to six groups. The six receivers, three years side by side, the sentence of the return on candidates, who funded the groups behind the 2024 climate ads for Harris, and who gave to the nonprofit as far as other returns show it. What speaks against a big reading: it is legal and reported, most of its grants of 2024 were not marked political, a conservative group got $800,000, the return names no candidate, and no paper says how much of the money, if any, came from Gates. | [figures/bill_gatess_climate_network_put_11_million_into_election_politics_in_2024/](figures/bill_gatess_climate_network_put_11_million_into_election_politics_in_2024/) |
| In 2025, 73 media organisations had a Gates grant running, the most of any year. 51 have one listed to run into 2027 or later. | [figures/GR1-grants-running/](figures/GR1-grants-running/) |
| 89 of the 184 media organisations first appear on the Gates list in 2016 or later; 17 in 2025 or 2026 | [figures/GR6-who-joined-when/](figures/GR6-who-joined-when/) |
| 40 of the 13,730 names on the Gates Foundation's list of committed grants account for 43.0% of its $105.7 billion | [figures/gates-whole-list/](figures/gates-whole-list/) |
| $65,446,196 in 144 grants to 53 media organisations is filed under "U.S. Program" | [figures/GR5-us-program-roster/](figures/GR5-us-program-roster/) |
| One card: what the Gates Foundation's own list of committed grants holds for 19 well-known news outlets of the United States and Western Europe, one row a name with its sum, grants and years ($119,953,806 in 73 grants, 1998 to 2026), and at the top purpose lines of those grants in the foundation's own words. A selection of names made for this figure, not a ranking; commitments, not payments; a grant record shows money and its stated purpose, not what anyone published. | [figures/GN1-well-known-western-news-names/](figures/GN1-well-known-western-news-names/) |
| One card: the rows of GN1-well-known-western-news-names (19 well-known news outlets of the United States and Western Europe, $119,953,806 in 73 grants, 1998 to 2026, on the Gates Foundation's own list of committed grants) with one purpose line at the top in large type, whole, in the foundation's own words: the line of a $4,300,000 grant of August 2023 listed to theguardian.org. The line was chosen for its wording and is the only one of the 73 that holds the word foundation; a selection of names, not a ranking; commitments, not payments; a grant record shows money and its stated purpose, not what anyone published. | [figures/GN2-well-known-western-news-names-one-line/](figures/GN2-well-known-western-news-names-one-line/) |
| One card: what the Gates Foundation's own list of committed grants holds for 19 well-known news outlets of the United States and Western Europe, one row a name with its sum, grants and years, and the sum for the 19 as the one large number: $119,953,806 in 73 grants, 1998 to 2026. No purpose line is drawn. A selection of names made for this figure, not a ranking; commitments, not payments; 0.11% of the $105,742,498,514 on the whole list; a grant record shows money and its stated purpose, not what anyone published. | [figures/GN3-well-known-western-news-names-no-purpose-line/](figures/GN3-well-known-western-news-names-no-purpose-line/) |
| Where the grantees are on grants to serve Africa. Of 42,796 grants on the Gates Foundation list updated December 1, 2026, 9,042 name Africa. Dividing each commitment equally among its listed regions assigns $26.08 billion to Africa. Of that estimate, 65.8% was committed to grantees listed in the United States or Europe and 28.1% to grantees listed in Africa. The grantee’s listed country does not establish where the money was spent. | [figures/GR7-where-the-grantees-are-on-the-whole-list/](figures/GR7-where-the-grantees-are-on-the-whole-list/) |
| The Gates Foundation committed $5.1 billion to K-12 education in 3,699 grants, 2002 to 2026. The grants carry 1,112 names, about 1,100 after joining spellings, and every one is an organization. Public school districts are among them. | [figures/gates-k12-5-billion-who-the-grants-name/](figures/gates-k12-5-billion-who-the-grants-name/) |
| CNN has one grant of $4,600,000 "to report on gender equality", NPR twelve with $26,085,165, every one for news coverage, and Semafor two with $6,075,000 "to convene events". The table prints the purpose of each of the 15 grants word for word. | [figures/what_the_grants_to_cnn_npr_and_semafor_are_for/](figures/what_the_grants_to_cnn_npr_and_semafor_are_for/) |
| The Gates Foundation committed $12.35 billion to grantees with an address in Washington, D.C. and $7.10 billion to grantees in all 31 countries and territories of Asia on its list, 1994 to 2026. This is where the grantee sits, not where the money works. | [figures/washington_more_than_asia/](figures/washington_more_than_asia/) |
| The Gates Foundation committed $10,000,000 to the Bill, Hillary & Chelsea Clinton Foundation in July 2014, "for endowment support". It is one of 19 grants to that foundation, $35.8 million together, each year on a chart. | [figures/gates_money_for_the_clinton_foundations_endowment/](figures/gates_money_for_the_clinton_foundations_endowment/) |
| The Gates Foundation committed $77.4 million in 14 grants that name a Chinese health commission, the ministry itself or one of its centers, 2007 to 2023, most of it for HIV and tuberculosis. One grant of $150,000 names the Belt and Road Initiative. | [figures/gates_money_for_chinas_health_ministry/](figures/gates_money_for_chinas_health_ministry/) |
| The Gates Foundation committed $6.05 billion in 730 grants to the World Health Organization with its country and regional offices, 1998 to 2026. Only the GAVI Alliance has more on the list. | [figures/gates_6_billion_for_the_world_health_organization/](figures/gates_6_billion_for_the_world_health_organization/) |
| The Gates Foundation committed $8.3 million in eight grants to the World Economic Forum, 2002 to 2026, for named projects. | [figures/gates_money_for_the_world_economic_forum/](figures/gates_money_for_the_world_economic_forum/) |
| The Gates Foundation committed $18,101,476 in October 2015 to doorstep artificial insemination of cattle in Ethiopia and Tanzania. Its own page shortens it to "AI". | [figures/gates_grant_for_artificial_insemination_of_cows/](figures/gates_grant_for_artificial_insemination_of_cows/) |
| The Gates Foundation committed $85.7 million in 28 grants for bananas and plantains alone, 2005 to 2026, and $159.5 million in 40 grants with those that name other crops too. | [figures/gates_86_million_for_bananas/](figures/gates_86_million_for_bananas/) |
| The Gates Foundation committed $336.0 million in 265 grants whose stated purpose names the Common Core, the standards for math and English in American schools, 2008 to 2019. The most in one year is 84 grants in 2013. | [figures/gates_336_million_for_the_common_core/](figures/gates_336_million_for_the_common_core/) |
| The word "girls" is in the stated purpose of 268 Gates Foundation grants, the word "boys" in 10, four have both. The page lists all ten with their words. | [figures/gates_grants_that_say_girls_and_grants_that_say_boys/](figures/gates_grants_that_say_girls_and_grants_that_say_boys/) |
| The Gates Foundation committed $392.8 million in 109 grants to the New Venture Fund, a public charity in Washington, 2008 to 2024. The fund's tax return for 2022 lists $33.1 million to Arabella Advisors for administration, operations and management. | [figures/gates_393_million_to_the_new_venture_fund/](figures/gates_393_million_to_the_new_venture_fund/) |
| The Gates Foundation committed $500.9 million in 161 grants whose stated purpose names mosquitoes, 2006 to 2026, most of them to fight the insects and malaria, some to release mosquitoes that do not pass on dengue so easily. | [figures/gates_half_a_billion_dollars_for_mosquitoes/](figures/gates_half_a_billion_dollars_for_mosquitoes/) |
| The Gates Foundation has committed more than $1 billion to IHME, the institute at the University of Washington whose number the foundation announced in December 2025: child deaths "projected to rise for the first time this century". The number was a model. The page has all 28 grants, the press release, NPR's words, and what does not follow from it. | [figures/gates_1_billion_for_the_institute_that_counts_deaths/](figures/gates_1_billion_for_the_institute_that_counts_deaths/) |
| Four of the Gates Foundation's 42,796 grants mention conservatives in their stated purpose, $2.8 million together, and all four are for lobbying firms, two in Calgary and two in Washington. The page lists the clients of the firm in Washington and every other political word on the list. | [figures/gates_grants_that_mention_conservatives/](figures/gates_grants_that_mention_conservatives/) |
| In 2021, 51 of the Gates Foundation's 2,044 grants had the word "Black" in their stated purpose and 3 had AI. In 2026, to December 15, it is 0 and 251 of 2,533. The table counts both words year by year, and the page lists the grants that still go to groups with such a name. | [figures/gates_grants_that_say_black_and_grants_that_say_ai/](figures/gates_grants_that_say_black_and_grants_that_say_ai/) |
| Of every $100 on the Gates Foundation's list, $18.21 is in grants whose stated purpose names vaccines and about 50 cents in grants that name water. The foundation's topic Water, Sanitation and Hygiene has $1.63. | [figures/gates_grants_that_name_vaccines_and_grants_that_name_water/](figures/gates_grants_that_name_vaccines_and_grants_that_name_water/) |
| The Gates Foundation committed $1,108.0 million in 122 grants to 29 drug and vaccine companies and $153.6 million in 41 grants to 19 health ministries in Africa. Pfizer alone has $174.8 million. The list of companies is ours and stands on the page with every name, and so does the harshest cut, $668 against $548 million. | [figures/gates_grants_to_drug_companies_and_to_african_health_ministries/](figures/gates_grants_to_drug_companies_and_to_african_health_ministries/) |
| The Gates Foundation committed more than $20 million to reach believers in the United States on foreign aid, global health and the survival of mothers and children abroad. Its list has 8 such grants before 2024 and 31 since. An AI model judged 229 grants by a written rule, and every answer is in the table. | [figures/gates_grants_to_reach_american_believers/](figures/gates_grants_to_reach_american_believers/) |
| The Gates Foundation committed $3.35 billion in 3,109 grants of its division Global Policy and Advocacy alone, 1999 to 2026, and $7.11 billion with the grants it shares with other divisions. The page gives the grants about lawmakers in the foundation's own words. | [figures/gates_division_for_policy_and_advocacy/](figures/gates_division_for_policy_and_advocacy/) |
| The Gates Foundation committed $2,509,557 in September 2025 to the science channel Kurzgesagt for videos that "showcase how ODA commitments have saved and are improving lives". The channel names the foundation on its own sponsors page. | [figures/gates_grant_for_foreign_aid_videos_by_kurzgesagt/](figures/gates_grant_for_foreign_aid_videos_by_kurzgesagt/) |
| The Gates Foundation committed $189.8 million in 105 grants for toilets, 2011 to 2025, $108.8 million of it with the word "reinvented". | [figures/gates_190_million_for_toilets/](figures/gates_190_million_for_toilets/) |
| The Gates Foundation committed $919.1 million in 198 grants to the CDC, the NIH, the FDA and the three private foundations that Congress set up beside them, 1999 to 2026: $759.1 million to the foundations, $160.0 million to the agencies. | [figures/gates_money_for_the_cdc_nih_and_fda/](figures/gates_money_for_the_cdc_nih_and_fda/) |

## Reproduce

```sh
python3 --version
python3 -I reproduce.py --verify-files
python3 -I reproduce.py --figure all
```

Use Python 3.10 or newer. The last command writes a new folder under `out/`.
It rebuilds the media grants, organisations, exclusions, facts, HTML and
figure ledgers for all three figures.
Use `--figure committed` for commitments and `--figure paid-2015-2024` for the ten-year figure.
With no flag or with `--figure paid`, the command rebuilds the eight-year figure. See [AGENTS.md](AGENTS.md) for the optional steps.

The figures under [posted/](posted/) have their own command:

```sh
python3 -I reproduce_posted.py --verify-files --figure all
python3 -I reproduce_posted.py --figure all
```

It recounts each figure from `data/committed/`, writes its page without a browser and compares the tables, the record of every
element and the page with the folder's expected files. Use `--figure GO1` (or GO3, GS5, GR4, GQ1, GR2, GR3) for one figure.
The last line is `REPRODUCED` or `NOT REPRODUCED`. Each folder's `REPRODUCE.md` gives the levels reached and how far a render
with another browser can differ.

## Data provenance

| File | Source |
| --- | --- |
| [grants_paid_2017_2024.tsv](data/grants_paid_2017_2024.tsv) | Every grant row read from the foundation's public IRS Form 990-PF XML files. |
| [payee_classification.tsv](data/payee_classification.tsv) | Both model readers' classes for each distinct filed name, the author's final class and reasons for rulings, and the organisation labels used in the figure. |
| [lookup_payees.tsv](data/lookup_payees.tsv) | Filed names sent to lookup and whether the foundation's grant list or an organisation's page established the identity. |
| [committed_list_media_grants_2017_2024.tsv](data/committed_list_media_grants_2017_2024.tsv) | Media grants dated within the window from the foundation's list of grants committed, marked “Updated 1 December, 2026”. Reproduces the comparison sentence on the figure. |
| [returns.tsv](data/returns.tsv) | IRS object IDs and public XML addresses, with totals computed from the grants table and a record of which filed total lines were checked. |
| [copy.json](data/copy.json) | Figure text templates and the original figure build time. |
| [grants_committed.tsv](data/committed/grants_committed.tsv) | All grants in the saved foundation list, with the purpose column omitted. Every other column is published as listed. |
| [grantee_classification.tsv](data/committed/grantee_classification.tsv) | The two model readers' classes, final class, organisation labels and countries, and the author's reasons for rulings. |
| [SOURCE.tsv](data/committed/SOURCE.tsv) | The saved foundation CSV's name and address, its size, SHA-256 and update line. |
| [Committed copy.json](data/committed/copy.json) | Figure text templates and the original figure build time. |
| [grants_paid_2015_2024.tsv](data/paid_2015_2024/grants_paid_2015_2024.tsv) | Grant rows in order from each public IRS return. |
| [Ten-year payee classifications](data/paid_2015_2024/payee_classification.tsv) | Both readers' classes for each filed name, final class, organisation labels, country and reasons for rulings. |
| [Ten-year payee lookups](data/paid_2015_2024/lookup_payees.tsv) | Filed names looked up for both paid tables and whether the lookup identified them. |
| [Employee matching gifts](data/paid_2015_2024/employee_matching_gifts_not_counted.tsv) | Itemised grants to media-class payees left out of the ten-year figure under the matching-gift rule. |
| [Ten-year copy.json](data/paid_2015_2024/copy.json) | Ten-year figure text templates and the original build time. |
| [Eight-year unidentified names](data/reader_unidentified_payees.tsv) and [ten-year unidentified names](data/paid_2015_2024/reader_unidentified_payees.tsv) | Filed names that at least one initial reader marked as an unknown organisation. |
| [posted/](posted/) | For each posted figure: the picture, `facts.tsv` and `rows.tsv` counted from `data/committed/`, `record.tsv`, the build script and its inputs, `MANIFEST.tsv` with each file's source, and `REPRODUCE.md`. The crops of the foundation's six grant pages are under `posted/GQ1-six-grants-in-the-foundations-own-words/input/crops/`, each with its page address. |

[expected/](expected/) holds the reference tables, HTML, ledgers and checks
for the eight-year figure. [expected/paid_2015_2024/](expected/paid_2015_2024/)
holds the ten-year references, and [expected/committed/](expected/committed/)
holds the committed references. In each number ledger the provenance
labels refer to the published inputs. The values and visible text match
the delivered figures.
The HTML loads the original fonts from embedded copies.
The foundation's purpose text is left out of the tables. Three reasons and
findings quote a few words of a grant's purpose as their basis.
On 5 rows of the ten-year grant table (1 of them in the eight-year table) the tax return itself gives a sentence
that also appears on the foundation's list, in place of a program area. The returns' text is published as filed.
[method/](method/) holds the reader briefs, the findings and dispositions,
the page checks and changes from the previous versions. The [correction's
changes table](method/changes_in_corrected_paid_figure.tsv) lists no
organisation with a changed amount. The PNGs are the
delivered images. Their SHA-256 values are in [figure/SHA256SUMS](figure/SHA256SUMS).

## Figures as posted

[POSTED.md](POSTED.md) lists every figure of this repository that has been posted on X, with the post, its time and the
file here. The figures posted on 7 December 2026 are under [posted/](posted/), one folder each. A folder holds the picture as
posted, the tables behind every mark and printed number (`facts.tsv`, `rows.tsv`, `record.tsv`), the build script with every
input it reads, and `REPRODUCE.md`, directions for rebuilding the figure. All are drawn from the foundation's list of
committed grants and the classification of its media grantees in [data/committed/](data/committed/), by my count.

| Figure | What it counts |
|---|---|
| [The ten news outlets with the most committed](posted/GO1-top-ten-news-outlets/) | News outlets ranked by the total committed to each. NPR is first with $26,085,165; the ten together have $122,757,719 in 81 grants. |
| [Media grants by the year of the grant](posted/GO3-media-grants-by-year/) | Every media grant counted whole in the year of its date, split by class. The largest year is 2016, with $47,253,780; $345,271,913 of $574,119,441 is in grants dated from that year on. |
| [Committed to media organisations since January 2025 (two panels)](posted/GS5-committed-since-january-2025/) | Grants dated January 2025 or later: $58,129,020 committed to 51 media organisations in 64 grants, with every organisation listed by the year of its grants. |
| [Media grants by the region each grant is labelled as serving](posted/GR4-region-served-four-regions/) | Each grant divided equally among the regions it is labelled as serving; where the grantee is located is the country the list prints on the grant's row. Of $175,225,025 in grants labelled as serving AFRICA, 50.3% is committed to grantees located in Africa. |
| [Six of its media grants in the foundation's own words](posted/GQ1-six-grants-in-the-foundations-own-words/) | The foundation's own pages for six of its media grants, chosen by the author for the plainness of their words: a selection, not a sample. Together the six grants are $11,506,420 committed. |
| [Media grants filed under Global Policy and Advocacy](posted/GR2-filed-under-global-policy-and-advocacy/) | Grants to news outlets and journalism organisations by the division the list files them under, a grant filed under several divisions divided equally: $257,979,267 of $383,241,242 (67.3%) is filed under "Global Policy and Advocacy". |
| [The fifteen largest grants to media in the foundation's own words](posted/GR3-fifteen-largest-grants-in-the-foundations-own-words/) | The fifteen largest single grants to media organisations, $113,779,977 together, each with its purpose as the list prints it. |

A figure that quotes grant purposes, or shows the foundation's own pages, has a `quotes.tsv` in its folder with the quoted
purposes exactly as the figure prints them; these are the only purposes in this repository. The six pages are a
selection, not a sample. No person checked these figures or their tables.

## Licence

The data, text and code are available under [CC BY 4.0](LICENSE). The
[fonts and their licence notices](fonts/FONTS.md) are under SIL OFL 1.1.
