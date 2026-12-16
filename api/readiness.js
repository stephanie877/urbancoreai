// Vercel serverless function: receives AI Readiness Scorer results from
// /ai-readiness-scorer and upserts the contact into the Urban Core
// GoHighLevel sub-account with the scores in custom fields.
//
// Required environment variable (set in Vercel, never committed):
//   GHL_PRIVATE_TOKEN  Private Integration token for the Urban Core
//                      sub-account, with the contacts.write scope.

const LOCATION_ID = 'gPlqnuYt27ucgp2BvqYE'; // Urban Core sub-account
const FIELDS = {
  total: 'Kk3ms1paORXibrCRuAta',      // AI Readiness Total Score
  band: 'W8WlDbUSVWgLkK7muksd',       // AI Readiness Band
  strategy: 'SoGQmC2XGlgHZRUxQE5p',   // Readiness - Strategy & Leadership
  data: '3qGbHZ0dYvF4TynGriI7',       // Readiness - Data Foundation
  systems: 'YryqA8ZYP1jEdioWjLUd',    // Readiness - Systems & Integration
  workflow: '8g76xk9muvfcr8KRjCC8',   // Readiness - Workflow & Process
  people: 'JG26HqQX0PRENCEaY8LB',     // Readiness - People, Adoption & Governance
  answers: 'xyypyxyUGbuN1ePL2mcn',    // AI Readiness Answers
  companyType: 'YJS44fXrHOAvfWB6kKrO', // Company Type (existing field)
  company: 'fNODnaAqoBF4oDPD8XnR',    // Company (existing field)
};
const INDUSTRIES = ['Architecture', 'Engineering', 'General Contractor', 'CRE Brokerage', 'CRE Debt-Equity', 'Developer', 'Interior Design', 'Other'];
const BANDS = ['Foundational', 'Developing', 'Ready', 'Advanced'];

const clip = (v, n) => String(v == null ? '' : v).trim().slice(0, n);
const num = (v) => {
  const x = Number(v);
  return Number.isFinite(x) ? Math.min(Math.max(x, 0), 25) : null;
};

module.exports = async (req, res) => {
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ ok: false });
  }
  let b = req.body;
  if (typeof b === 'string') {
    try { b = JSON.parse(b); } catch { b = {}; }
  }
  b = b || {};

  // Honeypot: bots fill the hidden "website" field. Pretend success.
  if (b.website) return res.status(200).json({ ok: true });

  const email = clip(b.email, 200);
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return res.status(400).json({ ok: false, error: 'email' });

  const token = process.env.GHL_PRIVATE_TOKEN;
  if (!token) {
    // Log the full lead so it can be recovered from Vercel logs until the token is set.
    console.error('readiness: GHL_PRIVATE_TOKEN is not set; lead not saved', JSON.stringify({ email, firstName: clip(b.firstName, 100), lastName: clip(b.lastName, 100), company: clip(b.company, 200), industry: b.industry, total: b.total, band: b.band, dims: b.dims, marketingConsent: b.marketingConsent === true }));
    return res.status(503).json({ ok: false, error: 'not_configured' });
  }

  const dims = b.dims || {};
  const band = BANDS.includes(b.band) ? b.band : '';
  const industry = INDUSTRIES.includes(b.industry) ? b.industry : 'Other';
  const customFields = [
    { id: FIELDS.total, field_value: num(b.total) },
    { id: FIELDS.band, field_value: band },
    { id: FIELDS.strategy, field_value: num(dims.strategy) },
    { id: FIELDS.data, field_value: num(dims.data) },
    { id: FIELDS.systems, field_value: num(dims.systems) },
    { id: FIELDS.workflow, field_value: num(dims.workflow) },
    { id: FIELDS.people, field_value: num(dims.people) },
    { id: FIELDS.answers, field_value: clip(b.answers, 6000) },
    { id: FIELDS.companyType, field_value: industry },
    { id: FIELDS.company, field_value: clip(b.company, 200) },
  ].filter((f) => f.field_value !== null && f.field_value !== '');

  const tags = ['ai-readiness-scorer', 'readiness-' + (band || 'unknown').toLowerCase()];
  if (b.marketingConsent === true) tags.push('email-consent-readiness-scorer');

  const body = {
    locationId: LOCATION_ID,
    firstName: clip(b.firstName, 100),
    lastName: clip(b.lastName, 100),
    email,
    companyName: clip(b.company, 200),
    source: 'AI Readiness Scorer (urbancoreai.com)',
    tags,
    customFields,
  };

  try {
    const r = await fetch('https://services.leadconnectorhq.com/contacts/upsert', {
      method: 'POST',
      headers: {
        Authorization: 'Bearer ' + token,
        Version: '2021-07-28',
        'Content-Type': 'application/json',
        Accept: 'application/json',
      },
      body: JSON.stringify(body),
    });
    if (!r.ok) {
      console.error('readiness: GHL upsert failed', r.status, (await r.text()).slice(0, 500));
      return res.status(502).json({ ok: false });
    }
    return res.status(200).json({ ok: true });
  } catch (e) {
    console.error('readiness: GHL request error', e && e.message);
    return res.status(502).json({ ok: false });
  }
};
