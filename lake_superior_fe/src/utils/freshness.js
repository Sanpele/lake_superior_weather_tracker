/**
 * Format a timestamp in the viewer's locale.
 * @param {string} iso - ISO 8601 time
 * @returns {string} Display text
 */
export function formatTime(iso) {
  return new Date(iso).toLocaleString()
}

/**
 * The warning to show when the backend says conditions are stale.
 * Staleness is decided on the server, so the viewer's clock never matters.
 * @param {{stale?: boolean, checked_at?: ?string}} data - /weather-report/ response
 * @param {(iso: string) => string} format - Formats the check time
 * @returns {?string} Warning text, or null when conditions are fresh
 */
export function staleNotice(data, format = formatTime) {
  if (data.stale !== true) return null
  const lastCheck = data.checked_at
    ? `The feed was last checked at ${format(data.checked_at)}.`
    : 'The feed has not been checked yet.'
  return `These conditions may be out of date. ${lastCheck}`
}
