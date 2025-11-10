# LinkedIn Search Implementation Summary

## Overview

This document summarizes the implementation of LinkedIn event search functionality for EventScope, where users can search for events on LinkedIn with filtering options and view results in the application.

## What Was Implemented

### Backend Changes

1. **New LinkedIn Scraper Module** (`events/scrapers.py`)
   - Complete LinkedIn scraper using Selenium WebDriver
   - Scrapes LinkedIn events based on keywords
   - Includes fallback to mock data when scraping fails
   - Handles duration filtering, date ranges, and custom filters

2. **Enhanced Search Endpoint** (`events/views.py`)
   - Updated `POST /api/events/search/` to support LinkedIn scraping
   - Added async job support for long-running scrapes
   - Implemented fallback mechanism for failed scrapes
   - Added new endpoints:
     - `POST /api/events/search/job/` - Create async search job
     - `GET /api/events/search/job/<job_id>/` - Get job status

3. **New Database Model** (`events/models.py`)
   - Added `SearchJob` model to track async scraping jobs
   - Stores job status, results, error messages
   - Supports job polling for async operations

4. **Updated Serializers** (`events/serializers.py`)
   - Enhanced `EventSearchSerializer` to support new fields:
     - `keyword` (or `keywords` for legacy)
     - `start_date`, `end_date` (optional)
     - `min_duration_minutes`, `max_duration_minutes`
     - `filters` (JSON object for custom filters)
   - Added `SearchJobSerializer` for async job tracking

5. **Dependencies Updated** (`requirements.txt`)
   - Added selenium==4.16.0
   - Added beautifulsoup4==4.12.2
   - Added requests==2.31.0
   - Added webdriver-manager==4.0.1

### Frontend Changes

1. **New API Service Layer** (`src/services/api.js`)
   - `searchEvents()` - Synchronous search API calls
   - `createSearchJob()` - Create async search jobs
   - `pollResults()` - Poll for async job results with exponential backoff
   - `searchEventsWithPolling()` - Unified interface for sync/async searches

2. **Updated HomePage** (`src/components/HomePage.jsx`)
   - Integrated API calls instead of just session storage
   - Added loading states ("Searching...")
   - Added error handling with user-friendly messages
   - Added LinkedIn badge: "💼 Sourcing results from LinkedIn — this may take a few seconds"
   - Shows error messages with retry capability

3. **Updated ResultsPage** (`src/components/ResultsPage.jsx`)
   - Loads API results from session storage
   - Displays real LinkedIn event data
   - Falls back to dummy data if no results
   - Normalizes API response format to match UI expectations
   - Shows "No events found" message when appropriate

## How It Works

### Search Flow

1. **User submits search:**
   - User enters keywords, dates, and selects LinkedIn platform
   - Clicks "Search Events"

2. **Frontend sends API request:**
   ```javascript
   POST /api/events/search/
   {
     "keyword": "health vaccination",
     "platform": "linkedin",
     "start_date": "2025-02-01T00:00:00Z",
     "end_date": "2025-03-01T23:59:59Z",
     "filters": {}
   }
   ```

3. **Backend processes request:**
   - Validates input
   - Calls LinkedIn scraper
   - Scraper attempts to fetch events from LinkedIn
   - If scraping fails, returns mock data as fallback

4. **Backend returns results:**
   ```json
   {
     "status": "ok",
     "platform": "linkedin",
     "results": [...]
   }
   ```

5. **Frontend displays results:**
   - Stores results in session storage
   - Navigates to Results page
   - Displays events with LinkedIn branding
   - Shows event details, links, and platform icons

### Async Job Flow (Optional)

For long-running scrapes:
1. Frontend calls `POST /api/events/search/job/`
2. Backend returns `{"status": "accepted", "job_id": "..."}`
3. Frontend polls `GET /api/events/search/job/<job_id>/`
4. When complete, results are available

## API Endpoints

### POST /api/events/search/

**Request:**
```json
{
  "keyword": "health vaccination",
  "platform": "linkedin",
  "start_date": "2025-02-01T00:00:00Z",
  "end_date": "2025-03-01T23:59:59Z",
  "min_duration_minutes": 30,
  "max_duration_minutes": 180,
  "filters": {
    "location": "Accra"
  }
}
```

**Response:**
```json
{
  "status": "ok",
  "platform": "linkedin",
  "results": [
    {
      "id": "linkedin-12345",
      "title": "Free Community Health Screening",
      "description": "Join us for free health checks...",
      "start_time": "2025-02-15T09:00:00Z",
      "end_time": "2025-02-15T12:00:00Z",
      "duration_minutes": 180,
      "url": "https://www.linkedin.com/events/12345",
      "source_platform": "linkedin",
      "location": "Accra, Ghana",
      "raw_metadata": {}
    }
  ]
}
```

### POST /api/events/search/job/

Create an asynchronous search job.

**Request:** Same as `/api/events/search/`

**Response:**
```json
{
  "status": "accepted",
  "job_id": "abc-123-def",
  "message": "Search job started"
}
```

### GET /api/events/search/job/<job_id>/

Get job status and results.

**Response:**
```json
{
  "job_id": "abc-123-def",
  "status": "completed",
  "platform": "linkedin",
  "keywords": "health vaccination",
  "results": [...],
  "created_at": "2025-02-01T10:00:00Z",
  "completed_at": "2025-02-01T10:05:00Z"
}
```

## Testing

### Manual Testing Steps

1. **Start backend:**
   ```bash
   cd backend
   python manage.py runserver
   ```

2. **Start frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Test LinkedIn search:**
   - Open http://localhost:5173
   - Enter keyword: "health"
   - Select dates
   - Select LinkedIn platform
   - Click "Search Events"
   - Verify results appear

### Automated Testing

```bash
# Run backend tests
cd backend
python manage.py test events

# Run frontend tests (when implemented)
cd frontend
npm test
```

## Key Features

✅ **LinkedIn Event Scraping** - Uses Selenium to scrape LinkedIn events  
✅ **Fallback System** - Returns mock data if scraping fails  
✅ **Filtering** - Supports date ranges, duration, and custom filters  
✅ **Async Jobs** - Optional async processing for long scrapes  
✅ **Error Handling** - Graceful error messages and retry capability  
✅ **Loading States** - User-friendly loading indicators  
✅ **LinkedIn Badge** - Shows "Sourcing from LinkedIn" message  

## Important Notes

⚠️ **LinkedIn Scraping Limitations:**
- LinkedIn may require authentication
- Rate limiting may apply
- Terms of Service compliance required
- For production, consider LinkedIn Marketing API

⚠️ **ChromeDriver Required:**
- Chrome browser must be installed
- WebDriver is auto-downloaded by webdriver-manager
- May require manual installation on some systems

## Deployment

See `README.md` for full deployment instructions including:
- Environment variables
- Database configuration (PostgreSQL recommended)
- Job queue setup (Celery/RQ for production)
- Security considerations
- Rate limiting

## Future Enhancements

- [ ] Implement real LinkedIn API integration
- [ ] Add authentication handling for LinkedIn
- [ ] Implement retry logic for failed scrapes
- [ ] Add rate limiting middleware
- [ ] Support additional platforms (Twitter, Facebook)
- [ ] Add caching for frequently searched keywords

