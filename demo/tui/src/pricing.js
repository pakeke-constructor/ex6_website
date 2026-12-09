export const PRICES = { apple: 0.5, bread: 2.25, milk: 1.2 };
export const CODES = { SAVE10: 10, HALF: 50 };

export function priceOf(sku) {
  return PRICES[sku];
}

export function applyDiscount(amount, code) {
  if (!code) return amount;
  const pct = CODES[code];
  // TODO: round to cents
  return amount - (amount * pct) / 10;
}
