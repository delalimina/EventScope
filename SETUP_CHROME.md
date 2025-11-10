# Setup Chrome for LinkedIn Scraping

## Problem
You're seeing "cannot find Chrome binary" errors because Google Chrome isn't installed or not found on your system.

## Solution

### Option 1: Install Chrome (Recommended for Real LinkedIn Scraping)

1. **Download and Install Chrome:**
   - Go to: https://www.google.com/chrome/
   - Download and install Google Chrome browser

2. **Verify Installation:**
   ```powershell
   cd EventScope-Utility\backend
   python check_chrome.py
   ```
   
   This will tell you if Chrome is properly installed.

3. **Restart Backend:**
   - Stop the backend server (Ctrl+C)
   - Restart it:
   ```powershell
   python manage.py runserver
   ```

4. **Test LinkedIn Search:**
   - Now when you search with "LinkedIn" platform, it will use real scraping
   - The scraper will attempt to fetch real events from LinkedIn

### Option 2: Use Without Chrome (Mock Data Only)

If you don't want to install Chrome:

**Current Behavior:**
- The system already works with mock/sample data
- Links point to LinkedIn's search page (which now works correctly)
- You get realistic-looking sample events

**What You Get:**
- Sample events relevant to your keywords
- Links that go to LinkedIn's search page for that keyword
- A blue info banner explaining these are samples
- Yellow "Sample" badges on event cards

---

## How to Check Which Mode You're In

### After installing Chrome and restarting backend:

1. Search with "LinkedIn" platform
2. Check the terminal/console output:
   
   **Real Scraping Mode:**
   ```
   Fetching LinkedIn events...
   Found 3 events
   ```
   
   **Mock Mode (Chrome not installed):**
   ```
   Scraper initialization error: Message: unknown error: cannot find Chrome binary
   Showing sample results (scraper unavailable)
   ```

### What to Do

**If you want REAL LinkedIn event scraping:**
- Install Chrome (Option 1 above)
- The system will automatically use real scraping when Chrome is available
- You'll get actual events from LinkedIn (when available)

**If you're OK with sample data:**
- Leave it as is
- The system works fine with mock data
- Links point to LinkedIn search pages
- You can still find real events by clicking the links

---

## Troubleshooting

### "Chrome driver initialization failed"

**Solution 1:** Install Google Chrome
```powershell
# Download and install from:
# https://www.google.com/chrome/
```

**Solution 2:** Use existing Chrome installation
- Find where Chrome is installed on your system
- Make sure it's in PATH

### "ChromeDriver version mismatch"

Update webdriver-manager:
```powershell
pip install --upgrade webdriver-manager
```

### "LinkedIn is blocking scraping"

This is normal. LinkedIn has protections. The system will:
1. Try to scrape first
2. If blocked, fall back to mock data
3. Links will still work and point to LinkedIn search

---

## Recommendation

**For Development/Testing:**
- Use mock data mode (no Chrome needed)
- Faster, no blocking issues
- Links work correctly

**For Production:**
- Install Chrome for real scraping
- Set up proper error handling
- Consider using LinkedIn's official API
- Implement rate limiting and authentication

