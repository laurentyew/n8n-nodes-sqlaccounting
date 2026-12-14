// One output item per customer. Credit terms are applied later, once customers are loaded.
const OUTSTANDING_FIELDS = ['outstanding', 'local_outstanding', 'balance', 'docamt'];

const today = new Date();
const amountOf = (inv) => {
  for (const f of OUTSTANDING_FIELDS) {
    const n = parseFloat(inv[f]);
    if (!Number.isNaN(n)) return n;
  }
  return 0;
};

const byCustomer = {};
for (const { json: inv } of $input.all()) {
  if (inv.cancelled === true || inv.cancelled === 'T') continue;
  const amount = amountOf(inv);
  if (amount <= 0) continue;
  const code = inv.code || 'UNKNOWN';
  byCustomer[code] ??= { code, invoices: [] };
  byCustomer[code].invoices.push({
    docno: inv.docno,
    docdate: String(inv.docdate).slice(0, 10),
    amount,
    daysOld: Math.floor((today - new Date(inv.docdate)) / 86400000),
  });
}

return Object.values(byCustomer).map((json) => ({ json }));
