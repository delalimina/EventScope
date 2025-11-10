# How to Run EventScope

## Quick Start Instructions

### Option 1: Manual Start (Recommended)

#### 1. Start Backend Server
Open **PowerShell** in the project root and run:

```powershell
cd EventScope-Utility\backend
.\venv\Scripts\Activate.ps1
python manage.py runserver
```

**Expected Output:**
```
Starting development server at http://127.0.0.1:8000/
```

**Keep this terminal open!**

#### 2. Start Frontend Server
Open a **NEW PowerShell** window and run:

```powershell
cd EventScope-Utility\frontend
npm run dev
```

**Expected Output:**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: http://192.168.x.x:5173/
```

**Keep this terminal open too!**

#### 3. Open the Application
- Go to: **http://localhost:5173**
- You should see the EventScope home page

---

## Troubleshooting "Failed to Fetch" Error

### Problem: "Failed to fetch" when searching

### Solution Steps:

1. **Check if backend is running:**
   - Open: http://127.0.0.1:8000/api/
   - Should see: `{"message": "Welcome to EventScope API", ...}`
   - If you get an error, the backend isn't running

2. **Check browser console:**
   - Open browser DevTools (F12)
   - Go to Console tab
   - Look for the exact error message
   - Common errors:
     - `ERR_CONNECTION_REFUSED` → Backend not running
     - `CORS error` → Check CORS settings
     - `Network request failed` → Backend not accessible

3. **Verify ports:**
   - Backend: http://127.0.0.1:8000
   - Frontend: http://localhost:5173
   - Check that these ports are not in use

4. **Check CORS:**
   - Backend CORS allows: `http://localhost:5173`
   - Verify in `backend/eventscope_backend/settings.py`

5. **Test API directly:**
   ```bash
   # In PowerShell
   curl http://127.0.0.1:8000/api/events/search/ -Method POST -ContentType "application/json" -Body '{"keyword":"test","platform":"linkedin"}'
   ```

### Quick Fixes:

**If backend won't start:**
```powershell
# Make sure you're in the backend directory
cd EventScope-Utility\backend

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
```

**If frontend can't connect:**
- Make sure backend is running first
- Check firewall settings
- Verify API_BASE in `frontend/src/services/api.js` is `http://localhost:8000/api/events`

**If still having issues:**
The frontend now has a fallback mode that will work even if backend is down, showing sample data instead.

---

## Testing the LinkedIn Search

Once both servers are running:

1. Go to: http://localhost:5173
2. Enter keyword: **"health vaccination"**
3. Select start date and end date
4. Click the filter button (🔍) and select **"LinkedIn"**
5. Click **"Search Events"**
6. Wait for results (may take a few seconds)
7. Results will appear on the Results page

---

## Expected Behavior

✅ **Backend running:** Real LinkedIn scraping (or mock data if scraping fails)  
❌ **Backend not running:** Fallback to sample data with notification

---

## Need More Help?

Check the browser console (F12) for detailed error messages and share them for troubleshooting.

