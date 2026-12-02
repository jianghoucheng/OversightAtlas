export function acknowledge(pending, receipt) {
  return pending.filter(op => op.ticket !== receipt.ticket);
}
