---
slug: cre-data-verification-before-crm-migration
industry: Commercial Real Estate
sector: cre
order: 1
date: 2026-12-15
meta_title: CRE CRM Data Verification Before Migration | Case Study
meta_description: A CRE brokerage checked 18,000 property ownership records against county data before a CRM migration. Where both listed an owner, 78% disagreed. How we verified it in 3–4 weeks.
---
# How a CRE Brokerage Avoided Migrating 20 Years of Bad Data
A commercial real estate firm was ready to move to a new CRM. We checked their ownership records against public sources first, and found that where both sources listed an owner, 78% of the records disagreed.
## At a Glance
- Industry: Commercial real estate, brokerage and investment sales
- Firm profile: Fewer than ten brokers, Mountain West
- Engagement: Data verification and cleanup, run as phase one of a CRM migration
- Timeline: 3–4 weeks
- Platforms: GoHighLevel, county assessor GIS data, ZeroBounce, Twilio Lookup, Python
- Key result: Roughly 18,000 properties with independently verified ownership, and a firm now live in its new CRM
## The Challenge
This firm had run the same industry-specific CRM for close to twenty years. It worked, in the sense that data went in. Getting anything useful back out was another matter. Exports timed out, the interface crawled, and notes their brokers had written on every property and contact since the early 2000s could not be pulled from the system at all.

That last part mattered most. Two decades of call notes, deal history and relationship context is the asset a brokerage actually owns. Addresses, phone numbers and ownership records can all be rebuilt from public sources if you lose them. Institutional memory cannot.

Suspicion had also been building about the ownership data. Brokers would call the contact listed on a building and learn they had sold it years earlier. Properties came to market that their own system showed as belonging to a client they had a relationship with. Nobody could say how widespread the problem was, because checking a single property meant opening a county website and searching by hand.

By then a move to a new CRM was already planned, and the default approach, as it usually is, was to export everything and import it on the other side.
## What We Did
**We treated the data as its own phase.** Before any CRM configuration started, verification was scoped as phase one with its own deliverables. The reasoning was simple. A migration copies whatever you hand it, and a new system full of records nobody trusts is worse than an old one, because now the bad data has a fresh coat of paint on it.

**Getting the notes out took a custom parser.** Their export turned out to be an obsolete XML spreadsheet format that standard tools cannot open, which is part of why the client had never managed to extract it. Once parsed, more than 53,000 individual notes came out, each one still attached to its contact. Just under 50,000 carried that link into the new system. The rest pointed at contacts that no longer existed after deduplication, and were kept in a separate file rather than discarded.

**Ownership was verified against public records, not the CRM.** Roughly 18,000 properties were checked against county assessor and parcel data, free public sources with no subscription data provider involved. Verification ran as a four-stage pipeline: exact address matching, then looser matching, then matching through the official state address registry for properties whose legal address differs from the street address everyone actually uses, and finally a pass on county parcel numbers that also expanded broker-style address ranges. Every stage recovered properties the one before it had missed.

**Emails and phones were graded, not assumed.** Each email address in the database went through deliverability testing. Phone numbers attached to a live contact or verified owner were classified by line type, which matters more than it sounds: texting a landline fails silently, and a large share of business numbers are VoIP lines that may not accept SMS at all.

**Nothing was deleted, and everything got a label.** Each record carries a field recording how it was verified, or stating plainly that it could not be. Records that failed went into clearly labeled files rather than the bin, since a property nobody can confirm today may still hold notes worth keeping. We finished with a blind quality check, pulling 25 verified records at random and re-checking each against county systems by hand. All 25 were correct.
## The Results
Ownership was the headline. Among properties where both the CRM and the county had an owner recorded, only 9% matched. Another 11% came close, usually the same person behind a differently named entity. What remained, 78% of those records, disagreed outright, which in most cases means the building changed hands and the CRM never caught up.

- Roughly 18,000 properties now carry a verified owner of record, along with mailing address, parcel number, assessed value and sale history
- Close to 8,000 of those owners were information the CRM had never held at all
- More than 53,000 notes came out of a system that could not export them, with just under 50,000 landing in the new CRM still attached to their contact
- Dead mailboxes stopped receiving campaigns, because every address was graded for deliverability first
- Phone numbers now sort by line type, separating what can receive a text from what cannot
- About a quarter of the property records carry addresses that no longer exist in any official record, mostly buildings lost to redevelopment, which is useful market intelligence in itself

Three to four weeks after starting, the firm went live in its new CRM with data its brokers can act on without checking it first.
## Why It Matters for Firms Like Yours
Replacing a CRM makes it tempting to treat data as a migration step, something the implementation handles on the way to the real work. That gets it backwards. Your data is the asset. A CRM is just where you keep it.

Build a new system on records nobody has checked and you fix nothing. You make the problem harder to see, because the interface is clean and the numbers look current. Brokers lose confidence within weeks, drift back to their own spreadsheets, and the firm ends up paying for software nobody opens.

Verification also costs less than most owners expect. Nearly all the ownership data here came from county assessor records, which are free and public. What you pay for is knowing where to look and staying disciplined about what counts as verified.

So if you are weighing a CRM change, give the data its own phase, its own scope and its own sign-off. Find out what you have before deciding where to put it. That first phase often pays for itself, because it tells you something about your own market you did not know. Here, it was that in about four out of five records with an owner in both places, the CRM and the county named different people.
