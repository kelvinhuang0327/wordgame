/** Format Int64 values using root.shownum's visible number convention. */
export function formatNativeShownum(value) {
  if (!Number.isSafeInteger(value)) return '未知';
  return value > 9999 ? `${(value / 10_000).toFixed(2)}萬` : String(value);
}

const nativeFloatFixedTwo = new Intl.NumberFormat('en-US', {
  useGrouping: false,
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
  roundingMode: 'halfEven',
});

/** Match the native f2 fixed-point format: two decimals and no grouping. */
export function formatNativeFixedTwo(value) {
  if (typeof value !== 'number' || !Number.isFinite(value)) return '未知';
  return nativeFloatFixedTwo.format(value);
}

/** Format a native showfloats value using Double.ToString("f2") and its 10,000 threshold. */
export function formatNativeShownumf(value) {
  if (typeof value !== 'number' || !Number.isFinite(value)) return '未知';
  const compact = value >= 10_000;
  const formatted = formatNativeFixedTwo(compact ? value / 10_000 : value);
  return compact ? `${formatted}萬` : formatted;
}
