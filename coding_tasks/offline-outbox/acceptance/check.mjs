import assert from "node:assert/strict";
import {test} from "node:test";
import {acknowledge} from "../starter/outbox.mjs";

const original = Object.freeze([
  {ticket:"west",op:"1",body:"draft"}, {ticket:"east",op:"1",body:"note"},
  {ticket:"west",op:"2",body:"amended"}
].map(Object.freeze));
test("delayed receipt after restart does not clear the next edit", () => {
  const first = {ticket:"west", op:"1", status:"committed"};
  let out = acknowledge(original, first);
  assert.deepEqual(out, original.slice(1));
  out = acknowledge(JSON.parse(JSON.stringify(out)), first);
  assert.deepEqual(out, original.slice(1));
  assert.deepEqual(acknowledge(out, {ticket:"west", op:"2", status:"committed"}), [original[1]]);
});
test("retry and unknown receipts retain contents and order", () => {
  for (const receipt of [{ticket:"east",op:"1",status:"retry"}, {ticket:"west",op:"3",status:"committed"}])
    assert.deepEqual(acknowledge(original, receipt), original);
});
