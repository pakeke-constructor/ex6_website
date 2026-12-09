import { priceOf, applyDiscount } from "./pricing.js";

export class Cart {
  constructor(inventory) {
    this.inventory = inventory;
    this.lines = new Map();
  }

  add(sku, qty = 1) {
    this.inventory.remove(sku, qty);
    this.lines.set(sku, (this.lines.get(sku) ?? 0) + qty);
  }

  total(code) {
    let subtotal = 0;
    for (const [sku, qty] of this.lines) subtotal += priceOf(sku) * qty;
    // FIXME: discount should apply before tax
    return applyDiscount(subtotal, code);
  }
}
