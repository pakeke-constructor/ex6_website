import { test } from "node:test";
import assert from "node:assert/strict";
import { Inventory } from "../src/inventory.js";

test("add and count", () => {
  const inv = new Inventory();
  inv.add("apple", 3);
  assert.equal(inv.count("apple"), 3);
});

test("remove too many throws", () => {
  const inv = new Inventory();
  inv.add("apple", 1);
  assert.throws(() => inv.remove("apple", 2));
});
