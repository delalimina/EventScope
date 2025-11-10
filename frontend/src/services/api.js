/**
 * API Service for EventScope
 * Handles all backend API calls for event searching
 */

const API_BASE = 'http://localhost:8000/api/events';

/**
 * Poll for async job results
 * @param {string} jobId - Job ID to poll for
 * @param {number} maxAttempts - Maximum number of polling attempts
 * @returns {Promise<Array>} - Event results
 */
async function pollResults(jobId, maxAttempts = 10) {
  let attempt = 0;
  
  while (attempt < maxAttempts) {
    await new Promise(resolve => setTimeout(resolve, 1000 * Math.pow(2, attempt))); // Exponential backoff
    
    const res = await fetch(`${API_BASE}/search/job/${jobId}/`);
    if (!res.ok) {
      throw new Error("Polling failed");
    }
    
    const data = await res.json();
    
    if (data.status === 'completed') {
      return data.results || [];
    }
    
    if (data.status === 'failed') {
      throw new Error(data.error_message || 'Search job failed');
    }
    
    attempt++;
  }
  
  throw new Error("Timed out waiting for search results");
}

/**
 * Search for events
 * @param {Object} payload - Search parameters
 * @param {string} payload.keyword - Search keyword
 * @param {string} payload.platform - Platform to search (linkedin, twitter, etc.)
 * @param {string} payload.start_date - Start date (ISO format)
 * @param {string} payload.end_date - End date (ISO format)
 * @param {number} payload.min_duration_minutes - Minimum duration in minutes
 * @param {number} payload.max_duration_minutes - Maximum duration in minutes
 * @param {Object} payload.filters - Additional filters
 * @returns {Promise<Object>} - Search results
 */
export async function searchEvents(payload) {
  try {
    const res = await fetch(`${API_BASE}/search/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ message: 'Request failed' }));
      throw new Error(err.message || 'Search failed');
    }

    const data = await res.json();
    return data;
  } catch (error) {
    console.error('Search error:', error);
    throw error;
  }
}

/**
 * Create an async search job
 * @param {Object} payload - Search parameters
 * @returns {Promise<string>} - Job ID
 */
export async function createSearchJob(payload) {
  try {
    const res = await fetch(`${API_BASE}/search/job/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ message: 'Job creation failed' }));
      throw new Error(err.message || 'Job creation failed');
    }

    const data = await res.json();
    return data.job_id;
  } catch (error) {
    console.error('Job creation error:', error);
    throw error;
  }
}

/**
 * Search with async job support
 * Handles both synchronous and asynchronous search requests
 * @param {Object} payload - Search parameters
 * @param {boolean} useAsync - Whether to use async job queue
 * @returns {Promise<Array>} - Event results
 */
export async function searchEventsWithPolling(payload, useAsync = false) {
  if (useAsync) {
    // Create async job
    const jobId = await createSearchJob(payload);
    
    // Poll for results
    const results = await pollResults(jobId);
    return results;
  } else {
    // Synchronous search
    const data = await searchEvents(payload);
    return data.results || [];
  }
}

export { API_BASE, pollResults };

