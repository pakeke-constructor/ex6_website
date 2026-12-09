import { test } from "node:test";
import assert from "node:assert/strict";
import { Inventory } from "../src/inventory.js";
import { Cart } from "../src/cart.js";

function setup() {
  const inv = new Inventory();
  inv.add("apple", 10);
  inv.add("bread", 2);
  return { inv, cart: new Cart(inv) };
}

test("total", () => {
  const { cart } = setup();
  cart.add("apple", 4);
  cart.add("bread");
  assert.equal(cart.total(), 4.25);
});

test("discount code", () => {
  const { cart } = setup();
  cart.add("bread", 2);
  assert.equal(cart.total("SAVE10"), 4.05);
});

test("stock decreases", () => {
  const { inv, cart } = setup();
  cart.add("apple", 4);
  assert.equal(inv.count("apple"), 6);
});
