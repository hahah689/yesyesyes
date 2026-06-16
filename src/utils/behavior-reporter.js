// Batch behavior event reporter
import { getToken } from './auth';

const REPORT_URL = '/api/v1/behavior/batch';
const MAX_RETRIES = 3;
const RETRY_DELAY = 2000; // 2 seconds

let pendingEvents = [];

export function queueEvent(event) {
  pendingEvents.push({
    ...event,
    _queued_at: Date.now(),
  });
}

export async function flushBatch() {
  if (pendingEvents.length === 0) return;

  const batch = [...pendingEvents];
  pendingEvents = [];

  let retries = 0;
  while (retries < MAX_RETRIES) {
    try {
      const token = getToken();
      const response = await fetch(REPORT_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ events: batch }),
      });

      if (response.ok) return;
      retries++;
    } catch (err) {
      retries++;
    }

    if (retries < MAX_RETRIES) {
      await new Promise((resolve) => setTimeout(resolve, RETRY_DELAY * retries));
    }
  }

  // After max retries, discard events to avoid memory issues
  console.warn(`Failed to report ${batch.length} behavior events after ${MAX_RETRIES} retries`);
}

// Periodic auto-flush every 3 seconds
setInterval(flushBatch, 3000);

// Flush before page unload
if (typeof window !== 'undefined') {
  window.addEventListener('beforeunload', () => flushBatch());
}
