// Turns the Stock Reorder Advice report into one WhatsApp message.
const MAX_ITEMS = 25; // WhatsApp text limit is 4096 characters
const CODE_FIELDS = ['code', 'itemcode', 'stockcode'];
const NAME_FIELDS = ['description', 'itemname', 'name'];
const QTY_FIELDS = ['balqty', 'balance', 'qty', 'quantity', 'onhand'];
const REORDER_FIELDS = ['reorderlevel', 'reorderqty', 'minqty', 'suggestqty'];

const pick = (row, fields) => {
  const f = fields.find((k) => row[k] !== undefined && row[k] !== null && row[k] !== '');
  return f ? row[f] : '';
};

const rows = $input.all().map((i) => i.json);
if (rows.length === 0) return [];

const lines = rows.slice(0, MAX_ITEMS).map((r) => {
  const code = pick(r, CODE_FIELDS);
  const name = pick(r, NAME_FIELDS);
  const qty = pick(r, QTY_FIELDS);
  const reorder = pick(r, REORDER_FIELDS);
  const stock = qty !== '' ? ` - ${qty} left` : '';
  const need = reorder !== '' ? ` (reorder ${reorder})` : '';
  return `- ${code} ${name}${stock}${need}`.replace(/\s+/g, ' ').trim();
});

const more = rows.length > MAX_ITEMS ? `\n...and ${rows.length - MAX_ITEMS} more` : '';
const date = new Date().toISOString().slice(0, 10);
const text = `*Low stock alert ${date}*\n${rows.length} item(s) need reordering:\n\n${lines.join('\n')}${more}`;

return [{ json: { text, count: rows.length } }];
