/**
 * Model root.censor's observed output dataflow. It calls String.Replace for
 * each term but discards every return value, then returns its original input.
 * The helper-built oldValue remains relevant only to unobserved exception cases.
 */
export function nativeCensorModel(value) {
  return value;
}

