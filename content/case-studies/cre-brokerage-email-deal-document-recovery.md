---
slug: cre-brokerage-email-deal-document-recovery
industry: Commercial Real Estate
sector: cre
order: 4
date: 2026-12-15
meta_title: Recovering Deal Documents From a Broker's Outlook | Case Study
meta_description: How a CRE brokerage recovered 6,400+ deal documents from one broker's Outlook archive in about three weeks, filed by property and linked to the emails they came from.
---
# How a Commercial Real Estate Brokerage Got Thousands of Deal Documents Out of One Broker's Inbox
A senior broker's deal files lived only in his email. In about three weeks, without changing how he works, more than 6,400 of them were filed by property in a shared drive.
## At a Glance
- Industry: Commercial real estate brokerage
- Firm profile: Fewer than ten brokers, Mountain West
- Engagement: Document recovery from archived email
- Timeline: About three weeks, pilot to near-complete run
- Platforms: Microsoft 365 (Exchange Online), Python, Claude, Google Drive
- Key result: More than 6,400 deal documents recovered from about 450 deal folders, each linked back to the emails it came from
## The Challenge
Brokers need two things that rarely live together: the document and the conversation that explains it. A purchase agreement means little without the thread showing which version was signed and what changed along the way.

The firm's senior principal broker had solved half of that problem by hand. For years he filed every deal's email into its own Outlook folder, one per property, until the archive held more than 1,800 folders and well over a hundred gigabytes. He could always find the conversation. He could rarely find the contract, because it sat as an attachment somewhere inside hundreds of messages.

Ownership was the bigger issue. Those documents existed nowhere else. Nobody else at the firm could reach them, and if his account were ever closed, Microsoft's default would delete the mailbox within about 30 days. A large part of the firm's deal history depended on one person's login.

There was also a deadline. The Microsoft interface the extraction relied on is scheduled for retirement in April 2027, so the window to do this cheaply was closing.
## What We Did
1. **Measure before promising.** We sized the archive first: 1,810 folders, 63,872 messages, 368 of the folders empty. A dry run on one 947-message deal folder showed what extraction would yield and how long it would take, before anything was written.
1. **Let AI do the first sort.** Not every folder was a deal. Plenty held vendor mail or personal matters. Claude pre-sorted more than 1,200 folder names into deal, personal and unclear, which left a short list for a person to judge instead of an 1,800-row chore. Only folders marked as deals were extracted. Personal correspondence never left the mailbox.
1. **Filter the noise.** Most email attachments are signature logos and inline images. The extractor dropped those and removed exact repeat copies within each deal. A spot check caught one rule discarding signed contracts because their filenames began with "Signed", and we fixed it before the full run.
1. **Keep the link to the conversation.** Every property folder carries an index listing each email a document arrived in: date, sender, subject and message ID. Anyone can find the document in the drive and reach its context with one search in Outlook.
1. **Run in resumable nightly batches.** The tool logged each finished folder, so a dropped connection or a sleeping laptop cost one folder, not the night. It worked smallest folders first, which put most of the deals into the shared drive in the first two runs.

Throughout, the extraction only read the mailbox. It never moved or deleted a single message.
## The Results
More than 6,400 deal documents, about 4 GB, are now filed by property in a shared drive, recovered from roughly 450 deal folders. The largest remaining folders are finishing in the final runs.

Getting there meant throwing a lot away. About 10,900 junk attachments were filtered out and roughly 1,900 exact repeat copies removed, so the folders hold documents, not logos. Each one is traceable to its source emails through a per-property index. Nothing changed in the mailbox, and the broker kept working exactly as before.

The firm also came away with a retention plan it can act on: put a hold on the mailbox and keep the documents in a firm-owned shared library, not anyone's personal drive.

One finding changed the plan. Guessing a document's type from its filename worked for only about a third of files, so type labels stayed out of the filenames. A wrong label baked into a filename is worse than none.
## Why It Matters for Firms Like Yours
Many brokerages have at least one long-tenured principal whose deal history lives in a personal inbox. That works right up until the day they retire, and then the history is gone or locked away. Recovering it doesn't require a new system or a change in anyone's habits. What it takes is a careful read of what's already there, plus a decision about where the files should live once they're out.

Start with the risk, not the tool. Measure the archive and decide which folders matter. Then keep the email context attached to every document you pull out, because a contract without its thread is half a record. Clean, firm-owned records come first. Search and CRM integration are only as useful as the files underneath them.
