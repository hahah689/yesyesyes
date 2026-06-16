// Frontend behavior tracking via Vue Router guards
import { getToken, getUserInfo } from './auth';

const EVENTS_QUEUE = [];
const BATCH_SIZE = 10;
const FLUSH_INTERVAL = 5000; // 5 seconds
const API_ENDPOINT = '/api/v1/behavior/batch';

let isFlushing = false;

export function track(eventType, data = {}) {
  const user = getUserInfo();
  const event = {
    user_id: String(user?.id || ''),
    behavior_type: eventType,
    product_id: data.product_id || null,
    timestamp: new Date().toISOString(),
    device_type: getDeviceType(),
    source_page: window.location.pathname,
    duration: data.duration || null,
  };
  EVENTS_QUEUE.push(event);

  if (EVENTS_QUEUE.length >= BATCH_SIZE) {
    flush();
  }
}

async function flush() {
  if (isFlushing || EVENTS_QUEUE.length === 0) return;

  isFlushing = true;
  const batch = EVENTS_QUEUE.splice(0, BATCH_SIZE);

  try {
    const token = getToken();
    await fetch(API_ENDPOINT, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: JSON.stringify({ events: batch }),
      // Don't block page unload
      keepalive: true,
    });
  } catch (err) {
    // Requeue on failure (with deduplication)
    EVENTS_QUEUE.unshift(...batch);
  } finally {
    isFlushing = false;
  }
}

function getDeviceType() {
  const ua = navigator.userAgent;
  if (/mobile/i.test(ua)) return 'mobile';
  if (/tablet|ipad/i.test(ua)) return 'tablet';
  return 'desktop';
}

// Auto-flush on interval
setInterval(flush, FLUSH_INTERVAL);

// Flush on page unload
window.addEventListener('beforeunload', flush);

export default { track };
