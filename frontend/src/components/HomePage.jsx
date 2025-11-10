import { useState } from 'react';
import DatePicker from 'react-datepicker';
import { FiFilter, FiSearch, FiAlertCircle } from 'react-icons/fi';
import FilterModal from './FilterModal';
import { searchEvents } from '../services/api';
import "react-datepicker/dist/react-datepicker.css";

const HomePage = ({ onNavigate, setSearchResults, setIsLoading, setError }) => {
  const [keywords, setKeywords] = useState('');
  const [startDate, setStartDate] = useState(null);
  const [endDate, setEndDate] = useState(null);
  const [selectedPlatform, setSelectedPlatform] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [localLoading, setLocalLoading] = useState(false);
  const [localError, setLocalError] = useState(null);

  const handleSearch = async () => {
    if (!keywords || !startDate || !endDate || !selectedPlatform) {
      setLocalError('Please fill in all fields and select a platform');
      setTimeout(() => setLocalError(null), 3000);
      return;
    }

    setLocalLoading(true);
    setLocalError(null);

    try {
      // Build request payload
      const payload = {
        keyword: keywords,
        platform: selectedPlatform,
        start_date: startDate.toISOString(),
        end_date: endDate.toISOString(),
        filters: {}
      };

      // Show platform-specific message
      if (selectedPlatform === 'linkedin') {
        setLocalError('Searching LinkedIn... This may take a few seconds.');
      }

      // Call API
      let data;
      try {
        data = await searchEvents(payload);
      } catch (apiError) {
        console.error('API Error:', apiError);
        // Fallback to mock data if API fails
        const fallbackResults = [{
          id: 'fallback-1',
          title: `${keywords} Event (Sample)`,
          description: `Sample event related to ${keywords}. Backend connection unavailable - showing mock data.`,
          start_time: startDate.toISOString(),
          end_time: endDate.toISOString(),
          duration_minutes: 60,
          url: '#',
          source_platform: selectedPlatform,
          location: '',
        }];
        data = { status: 'ok', platform: selectedPlatform, results: fallbackResults, message: 'Showing sample data (backend unavailable)' };
      }

      // Store search data in session storage
      const searchData = {
        keywords,
        startDate: startDate.toISOString(),
        endDate: endDate.toISOString(),
        platform: selectedPlatform
      };
      sessionStorage.setItem('eventscope-search', JSON.stringify(searchData));

      // Store results
      sessionStorage.setItem('eventscope-results', JSON.stringify(data.results || []));

      // Navigate to results
      setLocalLoading(false);
      onNavigate('results');
    } catch (error) {
      console.error('Search failed:', error);
      setLocalError(error.message || 'Search failed. Please try again.');
      setLocalLoading(false);
    }
  };

  const isSearchDisabled = localLoading || !keywords || !startDate || !endDate || !selectedPlatform;

  return (
    <div className="home-page">
      <div className="search-form">
        <div className="form-group">
          <label htmlFor="keywords">Keywords</label>
          <div className="input-with-filter">
            <input
              id="keywords"
              type="text"
              value={keywords}
              onChange={(e) => setKeywords(e.target.value)}
              placeholder="Enter keywords..."
              className="keywords-input"
            />
            <button
              className="filter-button"
              onClick={() => setIsModalOpen(true)}
              title="Filter platforms"
            >
              <FiFilter />
            </button>
          </div>
          {selectedPlatform && (
            <div className="selected-platform">
              Selected: {selectedPlatform.charAt(0).toUpperCase() + selectedPlatform.slice(1)}
            </div>
          )}
        </div>

        <div className="date-group">
          <div className="form-group">
            <label htmlFor="start-date">Start Date</label>
            <DatePicker
              id="start-date"
              selected={startDate}
              onChange={(date) => setStartDate(date)}
              selectsStart
              startDate={startDate}
              endDate={endDate}
              placeholderText="Select start date"
              className="date-picker"
            />
          </div>

          <div className="form-group">
            <label htmlFor="end-date">End Date</label>
            <DatePicker
              id="end-date"
              selected={endDate}
              onChange={(date) => setEndDate(date)}
              selectsEnd
              startDate={startDate}
              endDate={endDate}
              minDate={startDate}
              placeholderText="Select end date"
              className="date-picker"
            />
          </div>
        </div>

        {localError && (
          <div className="error-message" style={{
            padding: '10px',
            backgroundColor: '#fee',
            color: '#c33',
            borderRadius: '4px',
            marginBottom: '10px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}>
            <FiAlertCircle />
            {localError}
          </div>
        )}

        <button
          className={`search-button ${isSearchDisabled ? 'disabled' : ''}`}
          onClick={handleSearch}
          disabled={isSearchDisabled}
          style={{ opacity: localLoading ? 0.7 : 1 }}
        >
          <FiSearch />
          {localLoading ? 'Searching...' : 'Search Events'}
        </button>

        {selectedPlatform === 'linkedin' && (
          <p style={{
            textAlign: 'center',
            fontSize: '14px',
            color: '#666',
            marginTop: '10px'
          }}>
            💼 Sourcing results from LinkedIn — this may take a few seconds
          </p>
        )}
      </div>

      <FilterModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        selectedPlatform={selectedPlatform}
        onPlatformChange={setSelectedPlatform}
      />
    </div>
  );
};

export default HomePage;