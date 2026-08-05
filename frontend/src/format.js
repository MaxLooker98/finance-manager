// Shared currency formatting, used everywhere a £ amount is displayed —
// keeps every component consistent (and matches the Python side's
// `£{amount:,.2f}` convention, see CLAUDE.md).

export function formatCurrency(amount) {
  return new Intl.NumberFormat('en-GB', { style: 'currency', currency: 'GBP' }).format(amount)
}

// A whole-pound variant for places that don't need pence (e.g. chart axes),
// matching what GrowthProjector.jsx already did locally.
export function formatCurrencyWhole(amount) {
  return new Intl.NumberFormat('en-GB', {
    style: 'currency',
    currency: 'GBP',
    maximumFractionDigits: 0,
  }).format(amount)
}
