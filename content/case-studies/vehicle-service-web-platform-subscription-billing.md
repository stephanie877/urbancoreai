---
slug: vehicle-service-web-platform-subscription-billing
industry: Vehicle Service
sector: other
order: 7
date: 2026-12-15
meta_title: Service Business Web Platform and Subscription Billing | Case Study
meta_description: How a family-run vehicle service business got one pricing engine, subscription billing, a customer portal and marketing pointed at work it can actually deliver.
---
# How a Family-Run Vehicle Service Business Stopped Advertising Work It Couldn't Take
We rebuilt a two-sided service business on one platform covering subscription billing, self-service booking, automated reminders plus private document sharing, then repointed its marketing at work the shop could actually deliver.
## At a Glance
- Industry: Vehicle service and maintenance, serving commercial fleet accounts alongside retail repair customers
- Firm profile: Family-owned, single location in the Mountain West
- Engagement: Custom web platform, customer portal, subscription billing, plus CRM and transactional email integration
- Timeline: Multi-month phased build, ongoing
- Platforms: Next.js, Supabase, Stripe, Resend, GoHighLevel, Vercel
- Key result: One pricing engine behind every quote and every invoice, so an underpriced plan fails the build instead of quietly costing the shop money
## The Challenge
Two kinds of customer came through one front door. Commercial fleet accounts bought maintenance as a subscription priced on the miles their vehicles covered. Retail customers brought in one car, once, and wanted a price and a date. Everything the business did had to work for both, and almost nothing worked the same way for each.

That split made ordinary features risky. A fleet customer's bill depends on how many vehicles they run, so letting a customer add a vehicle to their own account means letting them edit their own invoice. Service status is calculated from a maintenance schedule that exists only for vehicles on a plan, so a retail vehicle with no schedule reads as "up to date". That is a claim about a car nobody has inspected. Pricing ran across several tiers, each carrying its own per-mile rate, labor rate, service intervals and feature list, plus a per-vehicle annual inspection add-on that had to prorate mid-term. Every one of those numbers appeared both on a marketing page and inside the billing code.

Marketing had a separate problem. Every page led with commercial fleet work, and the enquiries that came in were mostly for mobile fleet repair, meaning service at the customer's own yard. The shop doesn't do mobile work. It was spending its best page real estate generating leads it had to turn down.
## What We Did
**Put every price in one file.** Tier rates, labor rates, service intervals and the inspection add-on live in a single pricing module. Marketing pages read from it. So do the internal quote calculator and the billing code. Computing a plan total requires the add-on count as an argument, so a call site that forgets it won't compile. Undercharging became a build failure rather than a line item nobody notices.

**Kept the two customer types apart, in the data and in the words.** Account type drives one copy object carrying every label that differs between fleet and retail, including whether service status appears at all. Retail customers never see a maintenance verdict the shop hasn't earned the right to give. Underneath that, customers hold no write rights of any kind: every customer action goes through an API route that checks the session first, then writes with a privileged client. Mileage, which drives both reminders and billing baselines, is recorded by the shop. Fleet accounts cannot add vehicles at all, and the check enforcing that runs twice against two different fields, so one mislabelled record can't open the billing path.

**Automated the reminder loop without making it a nuisance.** A nightly job recomputes when each service is due from mileage trend rather than calendar time. It emails the customer only when the reminder tier escalates. Staff get their own daily digest of overdue and unusual items. A vehicle with no plan stays silent by design.

**Made consent provable.** Email and text consent are separate boxes, never pre-checked, and the exact wording shown on screen is written to the CRM record with a timestamp and IP address. That wording lives in one module, so the site and the carrier registration cannot drift apart.

**Repointed the site at deliverable work.** We restructured around general repair and kept the fleet subscription product at equal weight further down each page. Nothing anywhere mentions mobile service. The recurring-revenue product keeps its prominence, while the top of the funnel now points at work the shop can take today.
## The Results
One system now holds both halves of the customer base:

- Retail customers book and open an account in one form, registering a vehicle as they go, while fleet accounts keep subscription billing with automatic proration
- Quotes come off the same pricing engine the invoices use, including mid-call over the phone
- Reminders compute from actual mileage behaviour and escalate instead of repeating
- Private document sharing covers inspection reports and certificates, with access rechecked on every download
- Consent is captured in a form the business can defend, because the on-screen wording and the audit record come from one source

Everything above is live, and the retail booking path is in production. Adoption data isn't in yet, so this write-up reports capability rather than measured outcomes.
## Why It Matters for Firms Like Yours
Our most valuable decision on this project wasn't technical. It was declining to market a service the business couldn't deliver, even while demand for it arrived unprompted. Enquiries you have to decline are worse than fewer, better ones, because each declined enquiry still costs someone a phone call. Point the top of the funnel at current capacity. Treat the gap between what customers ask for and what you sell as a product question to answer later, rather than a marketing problem to paper over.

A second lesson is cheaper to apply. Most pricing errors in service businesses aren't decisions, they are drift, where a rate gets updated in one place and not another. Putting every number behind one module, and making the compiler enforce the arguments, costs very little at build time and removes a whole category of silent loss.
