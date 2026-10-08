/**
 * Sanitizes URLs to prevent JavaScript execution (XSS) via `href="javascript:..."`
 * and data URIs.
 *
 * @param {string|null|undefined} url - The candidate URL
 * @returns {string} Safe absolute or mailto URL, or "#" fallback if disallowed.
 */
export function getSafeUrl(url) {
  if (!url || typeof url !== 'string') {
    return '#';
  }

  const trimmed = url.trim();

  // Explicitly reject dangerous executable URI schemes
  if (/^(javascript:|data:|vbscript:)/i.test(trimmed)) {
    return '#';
  }

  // Allow standard web protocols and mailto
  if (/^(https?:\/\/|mailto:)/i.test(trimmed)) {
    return trimmed;
  }

  // If provided as a domain without scheme (e.g. "example.com" or "www.example.com")
  if (/^[\w-]+(\.[\w-]+)+/i.test(trimmed)) {
    return `https://${trimmed}`;
  }

  // If a relative path starting with /
  if (trimmed.startsWith('/')) {
    return trimmed;
  }

  return '#';
}

export default getSafeUrl;
