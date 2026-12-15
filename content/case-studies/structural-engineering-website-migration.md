---
slug: structural-engineering-website-migration
industry: Structural Engineering
sector: aec
order: 6
date: 2026-12-15
meta_title: Engineering Firm Website Migration With Zero Email Downtime | Case Study
meta_description: How a structural engineering firm moved off a custom WordPress site to a platform its marketing lead edits, with 50+ projects carried over and no email downtime.
---
# How a Structural Engineering Firm Stopped Needing a Developer to Change a Sentence
A Mountain West engineering firm moved off a custom WordPress build onto a platform its own marketing lead can edit, without a minute of email downtime.
## At a Glance
- Industry: AEC, structural engineering
- Firm profile: 10–20 employees, Mountain West
- Engagement: Website migration, rebuild, and DNS cutover
- Timeline: About three months
- Platforms: Squarespace, WordPress (legacy), Plesk-managed DNS, Microsoft 365
- Key result: The marketing lead now updates the site unaided
## The Challenge
The firm had a website it could not touch. It had been built years earlier on a custom WordPress backend, and every change — a new project, a staff departure, a corrected sentence — meant going back to whoever built it and waiting. So the changes mostly didn't happen. Job titles went stale. The team page listed people in an order nobody had chosen. Two open roles had nowhere to send applicants.

Their portfolio was the sharpest version of the problem. More than fifty completed projects sat on the site with no practical way to browse them, which is a real loss for a firm whose business development depends on putting relevant work in front of a prospect quickly.

Then there was the part that made this risky rather than merely overdue. Email ran through the same DNS zone as the website: Microsoft 365 mailboxes sitting behind two separate third-party mail-security services, with the records for all of it interleaved with the records pointing at the web server. Website migrations are routinely done by handing the whole domain over to the new platform. Do that here and the firm loses email on a Tuesday afternoon.
## What We Did
**Mapped the DNS zone before touching anything.** Every record was catalogued and classified: this one serves the website, this one routes mail, this one proves domain ownership to a mail vendor. That exercise surfaced three things nobody had flagged, including a legacy subdomain that would have started serving the wrong content the moment the main records changed. None of it was visible from outside the account.

**Rebuilt rather than ported.** Lifting a WordPress theme into a new platform reproduces the original problem in a new place. Content and all fifty-plus projects were rebuilt instead using Squarespace's native sections, so what the client inherits is a structure the platform supports on its own terms, and one that survives a redesign later.

**Designed the team page to be rearranged by the people on it.** Staff pages are quietly political; everyone checks where they appear. The original had been built as five separate fixed blocks, which made any reshuffle a developer task. We consolidated it into a single list the marketing lead reorders by dragging, with the founders presented separately.

**Built a careers page with resume intake,** routing applications to the right person internally rather than a generic inbox, so those two open roles finally had a destination.

**Staged the cutover as one transaction.** Old records out and new records in simultaneously, so the domain was never left without an answer. Throughout, the previous site stayed running untouched as a rollback path.
## The Results
The firm edits its own website now. That is the outcome that matters, and it is observable: content on the homepage has changed since handover, with new featured projects and revised copy, and none of it came from us. Their marketing lead is simply doing it. For a firm that previously had to ask permission to fix a typo, that is the whole point of the engagement.

Alongside that:

- Email was never interrupted. Not a bounced message, not an hour of degraded delivery. Mail records were identified up front and excluded from every change.
- Staff changes and reordering on the team page no longer require outside help.
- Applications from the careers page land with the right person instead of a shared inbox.
- Every one of the fifty-plus projects carried across intact.
- Throughout the cutover, rolling back to the previous site remained an option.
## Why It Matters for Firms Like Yours
Treat email as the primary risk in any website move. Most firms think of a migration as a website project, and most of the irreversible damage sits in DNS records that have nothing to do with the website. If your mail passes through a filtering service, or you have ever verified your domain with a vendor, those records live in the same place as the ones about to be changed. Ask whoever is doing the work to show you the inventory before they touch it. If they can't produce one, that's your answer.

Choose the platform your staff can actually operate. Picking the most capable tool is tempting. A better question is who will make the change eighteen months from now, once the person who built it has moved on. A site that needs a specialist is a site that stops being updated, and a stale website costs more in lost credibility than whatever capability you gained.

Judge the result by what happens after handover. The honest measure of a migration isn't launch day. It's whether, three months later, anyone inside the firm has changed anything at all. If nothing has moved, the project failed however good it looks.
