import assert from "node:assert/strict";
import {test} from "node:test";
import {nextActive} from "../starter/widget.mjs";

const opt = (id, disabled=false) => Object.freeze({id, disabled});
const rows = Object.freeze([opt("c"), opt("old", true), opt("a"), opt("b")]);
test("filter update and disabled/empty states", () => {
  assert.equal(nextActive(rows, "a", "refresh"), "a");
  assert.equal(nextActive(rows, "old", "refresh"), "c");
  assert.equal(nextActive([opt("gone", true)], "gone", "refresh"), null);
  assert.equal(nextActive([], null, "next"), null);
});
test("arrows wrap by stable ID and skip unavailable choices", () => {
  for (const [current, action, expected] of [
    ["c","next","a"], ["b","next","c"], ["c","prev","b"],
    ["missing","prev","b"], [null,"next","c"], ["a","prev","c"]
  ]) assert.equal(nextActive(rows, current, action), expected);
});
