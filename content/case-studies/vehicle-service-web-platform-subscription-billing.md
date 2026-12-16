---
slug: vehicle-service-web-platform-subscription-billing
industry: Vehicle Service
sector: other
order: 7
date: 2026-12-15
meta_title: Service Business Operating Platform and Subscription Billing | Case Study
meta_description: How a family-run vehicle service business got one system for intake, scheduling, two-sided billing, service history, reminders and bilingual phone coverage.
---
# How a Family-Run Vehicle Service Business Got an Operating System, Not Just a Website
We replaced a service business's web presence with the system it actually runs on: customer database, admin dashboard, two-sided billing, automated reminders and a bilingual phone agent.
## At a Glance
- Industry: Vehicle service and maintenance, serving commercial fleet accounts alongside retail repair customers
- Firm profile: Family-owned, single location in the Mountain West
- Engagement: Custom database and admin platform, public site, customer portal, subscription billing, plus CRM and transactional email integration, and a bilingual voice agent in testing
- Timeline: Multi-month phased build, ongoing
- Platforms: Next.js, Supabase, Stripe, Resend, GoHighLevel, Vercel
- Key result: Intake, scheduling, billing, service history and reminders all run from one system the shop owns
## The Challenge
Two kinds of customer came through one front door. Commercial fleet accounts bought maintenance as a subscription priced on the miles their vehicles covered. Retail customers brought in one car, once, and wanted a price and a date. Everything the business did had to serve both, and almost nothing worked the same way for each.

A subscription product raises the stakes on record-keeping. Mileage has to be tracked per vehicle, because it sets both the service schedule and the bill. Service history has to be durable, because it is the evidence the customer is getting what they pay for. Pricing ran across several tiers, each carrying its own per-mile rate, labor rate, service intervals and feature list, plus a per-vehicle annual inspection add-on that had to prorate mid-term. Those numbers needed to agree wherever they surfaced, from a marketing page to an invoice.

Those differences also made ordinary features risky. A fleet customer's bill depends on how many vehicles they run, so letting a customer add a vehicle to their own account means letting them edit their own invoice. Status is derived from a maintenance schedule that exists only for vehicles on a plan, so a retail vehicle with no schedule reads as "up to date". Which is a claim about a car nobody has inspected.

Marketing had a separate problem. Every page led with commercial fleet work, and the enquiries that came in were mostly for mobile fleet repair, meaning service at the customer's own yard. The shop doesn't do mobile work. It was spending its best page real estate generating leads it had to turn down.
## What We Built
**A database that models the business, not just the website.** Customers carry an account type that determines nearly everything downstream. Vehicles hold identity, mileage, odometer history and add-on flags. Separate tables cover per-vehicle service schedules, completed work history, appointments, open invoices and shop closures. Both customer types share one database rather than running as two products, which is what makes a single admin view and a single billing path possible.

Customers hold no write rights of any kind. Every customer action goes through an API route that validates the session, then writes with a privileged service account. Mileage, which drives reminders and billing baselines alike, is recorded only by the shop. Fleet accounts cannot add vehicles at all, and the check enforcing that runs twice against two different fields, so one mislabelled record can't open the billing path.

**Where the shop actually works: the admin dashboard.** This is where the shop's day is run from. Customer and vehicle records, including bulk import for vehicles arriving from a fleet's own list. Appointments moving through request, confirmation, in-progress and completion. Completed jobs write their own service record, deduplicated so a double-click doesn't duplicate the history. Shop availability and closure management, so the booking form can't offer a day nobody is in.

Alongside that sits a standalone quote calculator. Pricing a prospect mid-phone-call now runs off the same engine that generates the invoices, instead of someone working it out and hoping the invoice agrees later.

**One pricing engine behind every number.** Tier rates, labor rates, service intervals and the inspection add-on live in a single module. Marketing pages read from it. So do the quote calculator and the billing code. Computing a plan total requires the add-on count as an argument, so a call site that forgets it won't compile. Undercharging became a build failure rather than a line item nobody notices.

**Everything the customer sees.** Public pages cover the service lines, fleet plans, long-form articles and the legal pages that back carrier registration. Behind login, customers see their vehicles, appointment history, open invoices and shared documents. Retail customers sign themselves up: one form opens an account, registers a vehicle and books the first appointment together, rather than making someone phone in to get started.

Document sharing runs shop-to-customer only, with no public upload surface anywhere. Inspection reports and certificates go into private storage, and uploads bypass the application server entirely because a phone photo of a certificate routinely exceeds what a serverless request will carry. Downloads re-check account membership every time and expire within a minute.

**Wiring the tool chain together.** Stripe handles subscriptions with automatic proration, invoice generation and webhook-driven status updates, plus a repair routine that reconciles stored plan totals against the live subscription when they drift. Resend sends the transactional email, keyed to appointment status rather than to anything held in a browser session: request received, confirmed, in progress, and a completion message that carries the invoice and the ready-for-pickup notice together instead of sending two emails that each tell half the story. GoHighLevel receives confirmed appointments as CRM contacts, with opt-out enforced per channel rather than by tag. Overnight, a scheduled job recomputes service due dates from mileage trend rather than calendar time. It emails a customer only when their reminder tier escalates, and sends the shop its own digest of overdue and unusual items.

**Consent and compliance groundwork for texting.** Email and text consent are separate boxes, never pre-checked, and the exact wording shown on screen is written to the CRM record with a timestamp and IP address. That wording lives in one module, so the site and the carrier registration cannot drift apart. We also wrote the privacy policy and terms that support registration, and prepared the full carrier submission pack.

Texting is not live. Carrier registration for business messaging is a slow, document-heavy process that turns on the business's legal identity matching federal tax records exactly, and it is still in progress. Doing that groundwork now is what makes the registration survivable when it clears.

**Bilingual phone coverage, in testing.** English callers route to a person. Spanish callers reach an agent that knows what the shop does and doesn't service, declines to quote prices over the phone, and captures appointment details for human approval rather than confirming anything itself. That approval gate is deliberate: a voice agent that books directly is a voice agent that can promise a slot the shop can't honour.

**Repointing the site at deliverable work.** We restructured around general repair and kept the fleet subscription product at equal weight further down each page. Nothing anywhere mentions mobile service. Recurring revenue keeps its prominence, while the top of the funnel now points at work the shop can take today.
## The Results
- One system now covers the whole arc, from first enquiry through scheduling, the work itself, invoicing and service history
- Quotes for either customer type come off the same engine as the invoices, including mid-call
- Reminders compute from how a vehicle is actually driven and escalate instead of repeating
- Nobody reconciles a spreadsheet to bill a fleet subscription any more, and a plan changed mid-term repairs its own totals
- Consent is captured in a form the business can defend, because the on-screen wording and the audit record come from one source
- Spanish-speaking callers reach something useful instead of voicemail, pending the end of testing

Everything above is in production except the voice agent, which is in testing, and text messaging, which waits on carrier registration. Adoption data isn't in yet, so this reports capability rather than measured outcomes.
## Why It Matters for Firms Like Yours
Our most valuable decision on this project wasn't technical. It was declining to market a service the business couldn't deliver, even while demand for it arrived unprompted. Enquiries you have to decline are worse than fewer, better ones, because each declined enquiry still costs someone a phone call. Point the top of the funnel at current capacity, and treat the gap between what customers ask for and what you sell as a product question to answer later.

There is a second lesson, about where the work really is. Websites are the visible tenth of a build like this. The parts that change how a business operates are the data model, the internal tools nobody outside sees, and the rules about who is allowed to change what. Most pricing errors in service businesses aren't decisions, they are drift, where a rate gets updated in one place and not another. Putting every number behind one module costs very little at build time and removes a whole category of silent loss.
