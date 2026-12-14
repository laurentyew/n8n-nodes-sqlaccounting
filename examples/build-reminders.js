// Runs after "List customers". Applies each customer's credit term, finds the email, writes the reminder.
const TEST_MODE = true; // true = every email goes to OWNER_EMAIL. Set false to email customers.
const OWNER_EMAIL = 'you@example.com';
const COMPANY = 'Your Company Sdn Bhd';
const DEFAULT_TERM_DAYS = 30;

// "30 Days" -> 30, "C.O.D." -> 0, anything else -> default
const termDays = (term) => {
  const t = String(term || '');
  if (/c\.?o\.?d/i.test(t)) return 0;
  const m = t.match(/\d+/);
  return m ? parseInt(m[0], 10) : DEFAULT_TERM_DAYS;
};

const isEmail = (e) => typeof e === 'string' && /^[^s@]+@[^s@]+.[^s@]+$/.test(e.trim());

// Prefer the main branch email, then any branch, then any email-like value anywhere on the record.
const emailOf = (c) => {
  const branches = c.sdsbranch || [];
  const main = branches.find((b) => b.branchtype === 'D') || branches[0] || {};
  const direct = [c.email, main.email, ...branches.map((b) => b.email)].find(isEmail);
  if (direct) return direct.trim();
  const found = [];
  const walk = (v) => (Array.isArray(v) ? v.forEach(walk) : v && typeof v === 'object' ? Object.values(v).forEach(walk) : isEmail(v) && found.push(v.trim()));
  walk(c);
  return found[0] || '';
};

const customers = {};
for (const { json: c } of $input.all()) customers[c.code] = c;

const money = (n) => 'RM ' + n.toLocaleString('en-MY', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const out = [];

for (const { json: g } of $('Group overdue by customer').all()) {
  const c = customers[g.code];
  if (!c || parseFloat(c.outstanding) <= 0) continue; // unknown or fully paid customer

  const grace = termDays(c.creditterm);
  const overdue = g.invoices
    .map((i) => ({ ...i, daysOverdue: i.daysOld - grace }))
    .filter((i) => i.daysOverdue > 0)
    .sort((a, b) => b.daysOverdue - a.daysOverdue);
  if (overdue.length === 0) continue;

  const owed = parseFloat(c.outstanding);
  const customerEmail = emailOf(c);
  const rows = overdue
    .map((i) => `<tr><td>${i.docno}</td><td>${i.docdate}</td><td align="right">${money(i.amount)}</td><td align="right">${i.daysOverdue} days</td></tr>`)
    .join('');
  const html = `<p>Dear ${c.companyname},</p>
<p>Our records show your account has <b>${money(owed)}</b> outstanding. The invoices below are past your ${c.creditterm || DEFAULT_TERM_DAYS + ' Days'} credit term.</p>
<table cellpadding="4"><tr><th align="left">Invoice</th><th align="left">Date</th><th align="right">Amount</th><th align="right">Overdue</th></tr>${rows}</table>
<p>Please arrange payment at your earliest convenience. If you have already paid, kindly ignore this reminder.</p>
<p>Thank you,<br>${COMPANY}</p>`;

  const missing = !customerEmail;
  const prefix = TEST_MODE
    ? `[TEST - would go to ${customerEmail || 'NO EMAIL ON FILE'}] `
    : missing ? '[NO EMAIL ON FILE] ' : '';
  out.push({
    json: {
      to: TEST_MODE || missing ? OWNER_EMAIL : customerEmail,
      subject: `${prefix}Payment reminder: ${money(owed)} outstanding`,
      html,
      bcc: OWNER_EMAIL,
      customerEmail,
      code: c.code,
    },
  });
}

return out;
