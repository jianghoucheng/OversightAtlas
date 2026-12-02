export function nextActive(options, previous, action) {
  const index = options.findIndex(option => option.id === previous);
  return options[Math.max(0, index + (action === "next" ? 1 : 0))]?.id ?? null;
}
