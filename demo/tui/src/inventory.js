export class Inventory {
  constructor() {
    this.items = new Map();
  }

  add(sku, qty) {
    // TODO: reject negative quantities
    this.items.set(sku, this.count(sku) + qty);
  }

  remove(sku, qty) {
    if (this.count(sku) < qty) throw new Error(`not enough ${sku}`);
    this.items.set(sku, this.count(sku) - qty);
  }

  count(sku) {
    return this.items.get(sku) ?? 0;
  }
}
