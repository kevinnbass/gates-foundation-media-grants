# Gates's foundation committed $106 million to a database for children's records

![Cut-outs of the inBloom manual with boxes marked in yellow: Homeless, Pregnant, Single Parent, Victim, Perpetrator, Removed by Child Protective Services, Mother's significant other, Probation officer, Emotional Disturbance. Below, two bars on one scale: $106 million committed by Gates's foundation in two grants, $18.7 million of it a grant that was first start-up money and later money for closing down, and $1 million, the most that inBloom would owe the state for breaking privacy law. Then the contract, the letter of the state, and five days from October 11, 2012 to April 21, 2014.](CARD.png)

**A second card, one point only:**

![Gates's foundation backed a children's database with a box for "Pregnant"](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

The database was called inBloom. Its manual had a box for "Pregnant" and one for "Perpetrator". New York State signed the contract in October 2012 without asking the parents, and said that it didn't need their consent. The manual shows the boxes, not a real child marked "Pregnant" or "Perpetrator". Twelve parents sued and lost. **54 days** later a new law stopped the state.

## The money

The Gates Foundation's list of grants has two grants to the organization, together **$106,027,523**, from the [foundation's list](https://www.gatesfoundation.org/about/committed-grants) of December 15, 2026. The second one, $18,694,189, is described as money for closing it down. Committed doesn't mean paid.

| Month | Receiver | Committed | Purpose, in the foundation's words |
| --- | --- | ---: | --- |
| 2011-07 | Shared Learning Collaborative, LLC | $87,333,334 | [to build, manage, and promote the Shared Learning Infrastructure (SLI)](https://www.gatesfoundation.org/about/committed-grants/2011/07/opp1041367) |
| 2012-10 | inBloom, Inc. | $18,694,189 | [to support the completion of the wind down of operations in furtherance of the charitable objectives of the project](https://www.gatesfoundation.org/about/committed-grants/2012/10/opp1070519) |

Shared Learning Collaborative became a subsidiary of inBloom in January 2013. The second grant is dated October 2012. It began as start-up money: [the foundation's page as saved on February 1, 2014](https://web.archive.org/web/20140201193553/http://www.gatesfoundation.org/How-We-Work/Quick-Links/Grants-Database/Grants/2012/10/OPP1070519) lists it at $16,783,334, as seed funding for the start of a new nonprofit. In a copy of December 22, 2014 it has the words on closing down. So the date October 2012 is no sign that anybody planned the end back then.

By New York's contract, Gates and the Carnegie Corporation of New York were "the two foundations which have provided all funding to date for the formation of the SLI and the SLI Pilot" ([memo, page 6](https://www.classsizematters.org/wp-content/uploads/2013/01/NYSED-SLC-Agreement-10-2012.pdf)). Newspapers gave $100 million for both foundations together. A [report of 2017](https://datasociety.net/wp-content/uploads/2017/02/InBloom_feb_2017.pdf), page 6, gives $83.3 million for the first grant. I can't explain the difference. In November 2012 the Gates Foundation also committed $1,757,323 to New York City's school fund for work that included this system. It isn't in the sum.

## The boxes

A "box" here is an entry that the database could store about a child, as [inBloom's manual for developers](https://www.classsizematters.org/wp-content/uploads/2013/04/full-data-elements-to-be-uploaded-into-inBloom.pdf) lists it. These are examples, not all.

| What it is about | Words of the manual | List in the manual | Page |
| --- | --- | --- | ---: |
| What home is like | Homeless | StudentCharacteristicType | 51 |
| What home is like | Pregnant | StudentCharacteristicType | 51 |
| What home is like | Single Parent | StudentCharacteristicType | 51 |
| In a school discipline case | Victim | StudentParticipationCodeType | 51 |
| In a school discipline case | Perpetrator | StudentParticipationCodeType | 51 |
| Why the child left the school | Removed by Child Protective Services | ExitWithdrawType | 23 |
| Who is in the child's life | Mother's significant other | RelationType | 41 |
| Who is in the child's life | Probation officer | RelationType | 41 |
| Which disability the child has | Emotional Disturbance | DisabilityType | 18 |
| Who is in the child's life | Case Worker, CPS | RelationType | 40 |
| Who is in the child's life | Minister or priest | RelationType | 41 |
| Why the child left the school | Incarcerated in a state jail or federal penitentiary as an adult | ExitWithdrawType | 23 |
| Which kind of test | Personality test | AssessmentCategoryType | 4 |
| Which kind of test | Psychological test | AssessmentCategoryType | 4 |

The headings on the card are mine. The contract's own attachment says: "The domain types contain over 400 granular data elements and the flexibility to add more as needs evolve." (memo, page 12). inBloom didn't invent all of this: by the same page, its model of the data "is modeled after the Ed-Fi initiative, which provides alignment with many other common educational data initiatives". Ed-Fi is a standard for school data.

New York's education department wrote about its own data: "The exact data that will be available through the SLC is still a work in progress, but a good approximation of the probable final categories can be found in the list of data domains" ([letter, page 4](https://www.classsizematters.org/wp-content/uploads/2013/02/SED-response-letter-10.24.12.pdf)). That list has only broad headings, such as "Student" and "DisciplineIncident". It doesn't say whether pregnancy was in or out.

## Who signed, and who ran the work

New York's partner was a company, Shared Learning Collaborative, LLC, later a subsidiary of inBloom. The person who signed for it was at that time a deputy director of the Gates Foundation:

- The contract, page 2: "Title: Member Manager Date: September 27, 2012".
- The memo in the contract, page 5, gives the same person's address: "Chair, SLC Board of Managers In care of: Bill & Melinda Gates Foundation".
- Data & Society, page 8, on the same person in 2012: "then Deputy Director of Education for the Gates Foundation".

The memo, page 6, lists the people who led the company's work. Three of them have the title "Senior Program Officer, Bill & Melinda Gates Foundation": one was "leading the SLI work on data integration", one "leading the work on content and application interoperability", one "providing overall project management and coordinating the state consortium". One more was from Carnegie, and two outside firms sent staff.

## The contract

New York had signed the memo on April 13, 2012. It was for a trial, and its purpose was "to provide a non-binding expression of intent". New York signed the contract itself on October 11, 2012 ([contract](https://www.classsizematters.org/wp-content/uploads/2013/01/NYSED-SLC-Agreement-10-2012.pdf)). On consent, page 9: "Customer is responsible for obtaining all authorizations, consents, releases, and permissions necessary or desirable to store Customer Data in the SLI Service".

On break-ins, page 14: "Service Provider does not warrant that its electronic files containing Customer Data are not susceptible to intrusion, attack, or computer virus infection, but given the confidential nature of much of this Customer Data, Service Provider will (a) implement reasonable and appropriate measures"

What the company would owe the state:

| At most | For what | Exceptions | Page |
| ---: | --- | --- | --- |
| $1,000,000 | any breach of section 10.6, compliance with privacy law, over the whole term, or the direct damages if they are lower | no exception is printed with it | 15, section 11.5 |
| $100,000 | all other claims, over the whole term, or the direct damages if they are lower | not for fraud, gross negligence, willful misconduct, injury to persons, damage to property, or claims under section 12 on copyright and patents | 15, section 11.5 |
| $2,500,000 | professional liability insurance for each occurrence, $5,000,000 in all | required of the company | 16, section 13 |

$1,000,000 divided by [2.7 million students](https://datasociety.net/wp-content/uploads/2017/02/InBloom_feb_2017.pdf) is 37 cents. That is arithmetic on the contract's limit, not what a child would get. The money would be the state's, and the contract promises nothing to a single child.

The memo describes a group that was "to develop recommendations to the Company's governing board, known as the Board of Managers, regarding long-term governance, organization function and structure, and long-term business plan". Its members: "a representative providing a state perspective (currently the Executive Director of the Council of Chief State School Officers), a representative providing teacher union perspective, and representatives from Carnegie Corporation of New York and the Bill & Melinda Gates Foundation", and "five senior-level professionals ('External Advisors') who bring expertise and perspective regarding governance, education technology, development of new markets, government and policy, privacy" and other fields. It mentions no seat for parents. A separate advisory board for the privacy policy was planned (contract, page 13); who would sit on it isn't said.

## The state's answer to parents

Lawyers for [three parent and school groups](https://www.classsizematters.org/wp-content/uploads/2012/10/AG+letter-wletterhead.pdf) wrote on October 12, 2012. The state's education department answered on October 24 ([letter, page 4](https://www.classsizematters.org/wp-content/uploads/2013/02/SED-response-letter-10.24.12.pdf)):

> "we endorse FERPA's recognition that under circumstances such as exist for the SLC project, in order to provide educational benefits for New York's educators, students, and families, disclosure without individual parental consent is appropriate."

Just before that it says: "we disagree that 'consent' is mandated".

FERPA is the federal law on school records. On why it used inBloom, page 3: "It would be fiscally imprudent for SED to independently develop, build and maintain a system comparable to that offered by the SLC."

## From the signature to the end

| Day | What happened |
| --- | --- |
| 2012-10-11 | [New York signs the contract](https://www.classsizematters.org/wp-content/uploads/2013/01/NYSED-SLC-Agreement-10-2012.pdf) |
| 2013-11-13 | [Twelve parents from New York City sue](https://classsizematters.org/ny-lawsuit-filed-to-protect-student-privacy-and-block-inbloom/) |
| 2014-02-05 | [A judge dismisses their case](https://www.edweek.org/policy-politics/judge-dismisses-new-york-parents-lawsuit-against-inbloom/2014/02) |
| 2014-03-31 | [Both houses pass a law with the state budget and it is signed the same day](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=S06356&term=2013&Summary=Y&Actions=Y&Text=Y) |
| 2014-04-21 | [inBloom announces that it is closing](https://www.edweek.org/technology/inbloom-to-shut-down-amid-growing-data-privacy-concerns/2014/04) |

The law was a clause in the state budget. Data & Society, page 22, calls it "a 2014-2015 state budget with some unusual fine print".

One of the twelve parents, the mother of a fifth grader with special needs, [said](https://classsizematters.org/ny-lawsuit-filed-to-protect-student-privacy-and-block-inbloom/): "the state intends to provide this highly private information to vendors, without consulting me or asking for my permission".

The law says ([S. 6356-D, section 2-c](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=S06356&term=2013&Summary=Y&Actions=Y&Text=Y)): "The commissioner and the department are hereby prohibited from providing any student information to a SLISP and the commissioner and department shall take actions to immediately ensure that any student information provided to any SLISP shall be deleted from such SLISP and destroyed in a secure manner." SLISP is the law's name for an organization that collects student data under a contract with the state to feed it to dashboards for schools. Public bodies are left out of the ban. The same law says that "the state education department may contract with a board of cooperative educational services pursuant to paragraph b of subdivision 10 of section 163 of the state finance law for the provision of these educational data system services". Such a board is a public body of school districts.

inBloom's chief executive [wrote](https://web.archive.org/web/20140422154039id_/https://www.inbloom.org/): "the progress of this important innovation has been stalled because of generalized public concerns about data misuse, even though inBloom has world-class security and privacy protections". The Gates Foundation [said](https://www.edweek.org/technology/inbloom-to-shut-down-amid-growing-data-privacy-concerns/2014/04): "We believe the technology behind inBloom is an important part of making that a reality."

## Louisiana: names went in, too

In Louisiana real children's data was stored: "the state had been storing student data with inBloom so that vendors in the state’s Course Choice program could verify basic information, such as name, sex, and birth date, submitted by parents on applications" ([Education Week](https://www.edweek.org/policy-politics/louisiana-ends-data-storage-arrangement-with-inbloom/2013/05)). The state "announced in April that Louisiana was removing its student data from inBloom", "following controversy and parent protests" (Data & Society, page 19). The same article quotes inBloom's promise that "neither inBloom nor any other participating agency or vendor may sell, assign, lease, or commercially exploit confidential student data".

By January 2013, inBloom listed nine states as partners, "representing over 11 million students". That is the number of students in those states, not in the database: "many states were participating through one or a small number of pilot districts" ([Data & Society, page 19](https://datasociety.net/wp-content/uploads/2017/02/InBloom_feb_2017.pdf)). Three of the nine, Delaware, Georgia and Kentucky, only watched and never made concrete plans with the company, [Education Week](https://www.edweek.org/technology/inbloom-sputters-amid-concerns-about-privacy-of-student-data/2014/01) wrote on January 7, 2014.

## What speaks against a big reading

1. **The manual shows the boxes, not a real child marked "Pregnant" or "Perpetrator".**
2. **Names of New York's students went in for a test, and were deleted.** The state's deputy commissioner swore on December 23, 2013: "the data transferred for test purposes in or about December 2012 was a limited data set comprising student data, including names, only from school districts participating in RTTT" ([affidavit, paragraph 98, page 38](https://www.classsizematters.org/wp-content/uploads/2014/02/Ken-Wagner-Affidavit-00569563.pdf)). It "was available to inBloom only (not the data dashboard vendors) and was purged when no longer needed for test purposes in or about Spring 2013". The statewide file of about September 2013 "contained all of the available data in the data dictionary except student names, addresses and parent information". Names from Louisiana went in, too, see above. By the parents' account, New York's commissioner testified "that the state has already uploaded a large amount of personal student data to the inBloom cloud, only without student names attached, to help inBloom 'test' and develop their infrastructure" ([account](https://nycpublicschoolparents.blogspot.com/2016/01/part-iv-of-inbloom-saga-through-foiled.html)). By the same account, the commissioner and another official "avoided answering questions about what exact data elements were shared". Half a year earlier, it says, a New York City school official had revealed "that much confidential NYC student data has already been uploaded into the inBloom cloud"; whether names were in it isn't said. After the law, it quotes the state: "we have directed inBloom to securely delete the non-identifiable data that has been stored". A memo in the contract says: "In no event will Test Data include personal identifiers." On break-ins, the affidavit says of the parents who sued: "they cite no such problems with inBloom's services" (page 38).
3. **The manual shows what the database had room for.** It isn't a list of what New York planned to send.
4. **The state promised protection, and the data wasn't new.** "Student information will not be sold, publicly disclosed or used for commercial profit." It also wrote: "Again, the data to be maintained through the SLC are data already collected and used by schools and districts -- typically through third-party vendor relationships".
5. **The judge found the deal lawful.** As [Education Week](https://www.edweek.org/policy-politics/judge-dismisses-new-york-parents-lawsuit-against-inbloom/2014/02) quotes the ruling, the state's officials "have met their burden to show there was a reasonable basis for the decision to enter into the agreement with inBloom and that the disclosure and transfer of data will be for a legitimate purpose". It also quotes a passage on a sworn statement that "the new system can support more security features than that which is currently available in the systems which are being used by local school districts". Both passages stand on page 17 of the [ruling](https://www.classsizematters.org/wp-content/uploads/2014/02/Breslin-decision-2.5.14.pdf).
6. **The limits on what was owed have exceptions, and insurance was required.** See the table. Whether fraud or gross negligence would also lift the limit of $1,000,000 can be read in two ways; I take the plain one.
7. **The contract partner was a company, not the Gates Foundation.** Gates and Carnegie funded it, and a deputy director of the foundation signed for it, see above. A letter on the foundation's letterhead came with the contract.
8. **The plan wasn't secret.** The state wrote that "there have been at least two major discussions of the SLC and the framework of the planned instructional services system at public Board of Regents meetings, in December 2011 and April 2012", and that the contract was on its website.
9. **The parents didn't win alone.** "The New York State legislature was also feeling pressure from parents, activists, educators, and school district officials concerned about or opposed to inBloom."
10. **inBloom's side saw it differently.** It said that it had "world-class security and privacy protections".
11. **The commissioner's words are second hand.** They come from the parents' account of the hearing.

## Why schools joined

New York's plan worked by "tying eligibility for RTTT funding to participation in inBloom projects" ([Data & Society, page 21](https://datasociety.net/wp-content/uploads/2017/02/InBloom_feb_2017.pdf)). RTTT is Race to the Top, a federal grant program. Later there was to be a price: "inBloom representatives cited a range of $2 to $5 per student" (page 13). Data & Society says that it received money from the Gates Foundation in the past.

## The tables

- [The two grants](tables/the_two_grants.tsv)
- [The boxes](tables/the_boxes.tsv)
- [The limits of the contract](tables/the_limits_of_the_contract.tsv)
- [The days](tables/the_days.tsv)
- [The sentences](tables/the_sentences.tsv)

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved documents, `--papers FOLDER` finds every quotation, looks up every box and counts the grants again. [Addresses and file hashes](sources.tsv). The contract, the state's letter, the affidavit and the ruling are scans without text, so I read their passages by eye; the program compares the quotations with that transcript, not with the scan. The yellow is mine.
