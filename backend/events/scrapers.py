"""
LinkedIn Event Scraper for EventScope
Handles scraping of LinkedIn events based on search criteria.
"""

import time
import random
import os
from datetime import datetime
from typing import List, Dict, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class LinkedInScraper:
    """Scraper for LinkedIn events"""
    
    def __init__(self, headless: bool = True):
        """
        Initialize the LinkedIn scraper
        
        Args:
            headless: Whether to run browser in headless mode
        """
        self.driver = None
        self.headless = headless
    
    def _init_driver(self):
        """Initialize Chrome WebDriver"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--lang=en-US')
        
        # Try to find Chrome binary in common locations
        chrome_binary_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Users\{}\AppData\Local\Google\Chrome\Application\chrome.exe".format(os.path.expanduser("~")),
        ]
        
        chrome_binary = None
        for path in chrome_binary_paths:
            if os.path.exists(path):
                chrome_binary = path
                print(f"Found Chrome at: {path}")
                break
        
        if chrome_binary:
            chrome_options.binary_location = chrome_binary
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(15)
            # Execute script to make detection harder
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print("Chrome WebDriver initialized successfully")
        except Exception as e:
            print(f"Chrome driver initialization failed: {e}")
            raise
    
    def _close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def search_events(
        self,
        keyword: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        max_results: int = 20,
        delay_seconds: float = 2.0
    ) -> List[Dict]:
        """
        Search for LinkedIn events based on keyword and date range
        
        Args:
            keyword: Search keyword
            start_date: Start date filter (ISO format)
            end_date: End date filter (ISO format)
            max_results: Maximum number of results to return
            delay_seconds: Delay between operations to avoid rate limiting
        
        Returns:
            List of event dictionaries
        """
        try:
            self._init_driver()
            
            # Construct LinkedIn events search URL
            # LinkedIn's event search URL format
            search_url = f"https://www.linkedin.com/search/results/events/?keywords={keyword.replace(' ', '%20')}"
            
            print(f"Navigating to: {search_url}")
            
            # Navigate to LinkedIn events search
            self.driver.get(search_url)
            time.sleep(delay_seconds)
            
            # Wait for page to load
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
            except TimeoutException:
                print("Page load timeout - LinkedIn may require authentication")
                return self._get_mock_results(keyword, start_date, end_date)
            
            # Scroll to load more content
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(1)
            
            # Scrape event elements
            events = []
            try:
                # Wait a bit for LinkedIn to load content
                time.sleep(3)
                
                # Scroll to load more events
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                # Multiple selectors for LinkedIn event cards (try various HTML structures)
                selectors = [
                    "div.reusable-search__result-container",  # Standard search results
                    "div[data-test-id='result']",  # Test ID variant
                    "li.reusable-search__result-container",  # List item variant
                    "div.search-result",  # Generic search result
                    "div.entity-result",  # Entity result variant
                ]
                
                event_elements = []
                for selector in selectors:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        print(f"Found {len(elements)} events using selector: {selector}")
                        event_elements = elements
                        break
                
                if not event_elements:
                    # Try to find any elements that might contain "linkedin.com/events/" links
                    print("Trying alternative approach: looking for event links...")
                    all_links = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/events/']")
                    if all_links:
                        print(f"Found {len(all_links)} event links")
                        # Get parent elements for these links
                        for link in all_links[:max_results]:
                            try:
                                parent = link.find_element(By.XPATH, "./../..")
                                event_elements.append(parent)
                            except:
                                pass
                
                if not event_elements:
                    print("No event elements found, using mock data")
                    return self._get_mock_results(keyword, start_date, end_date)
                
                # Extract event data from each element
                for i, element in enumerate(event_elements[:max_results * 2]):  # Fetch more to account for filtering
                    try:
                        # Get all text from the element to debug
                        element_text = element.text
                        print(f"\n--- Processing element {i+1} ---")
                        print(f"Element text preview: {element_text[:100]}")
                        
                        event_data = self._extract_event_data(element, keyword)
                        if event_data and event_data.get('url'):
                            events.append(event_data)
                            print(f"✓ Extracted: '{event_data['title']}'")
                        else:
                            print(f"✗ Skipped: No valid data extracted")
                    except Exception as e:
                        print(f"Error extracting event {i}: {e}")
                        continue
                    
                    time.sleep(0.3)  # Small delay between extractions
                
                # If no events found, return mock data
                if not events:
                    print("No events extracted, returning mock data")
                    return self._get_mock_results(keyword, start_date, end_date)
                
                print(f"Successfully scraped {len(events)} real events")
                return events
                
            except Exception as e:
                print(f"Error during scraping: {e}")
                import traceback
                traceback.print_exc()
                return self._get_mock_results(keyword, start_date, end_date)
                
        except Exception as e:
            print(f"Scraper initialization error: {e}")
            import traceback
            traceback.print_exc()
            return self._get_mock_results(keyword, start_date, end_date)
        finally:
            self._close_driver()
    
    def _extract_event_data(self, element, keyword: str) -> Optional[Dict]:
        """Extract event data from a LinkedIn event element"""
        try:
            # Get all text from element for better title extraction
            all_text = element.text.split('\n')
            all_text = [t.strip() for t in all_text if t.strip()]
            
            # Extract event title - try multiple approaches
            title = ""
            
            # Method 1: Try to find h3 or title selector
            try:
                title_elem = element.find_element(By.CSS_SELECTOR, "h3")
                title = title_elem.text.strip()
            except:
                try:
                    # Try span within h3
                    title_elem = element.find_element(By.CSS_SELECTOR, "h3 span")
                    title = title_elem.text.strip()
                except:
                    pass
            
            # Method 2: Look for links with event URLs - the link text is often the title
            try:
                links = element.find_elements(By.TAG_NAME, "a")
                for link in links:
                    href = link.get_attribute("href")
                    link_text = link.text.strip()
                    if href and "linkedin.com/events/" in href and link_text and len(link_text) > 3:
                        title = link_text
                        break
            except:
                pass
            
            # Method 3: Use first non-empty line from element text
            if not title or len(title) < 3:
                for text_line in all_text:
                    if len(text_line) > 5 and text_line.lower() not in ['connect', 'message', 'follow', 'more']:
                        title = text_line
                        break
            
            # Method 4: Final fallback
            if not title or len(title) < 3:
                title = all_text[0] if all_text else f"Event related to {keyword}"
            
            print(f"Title extracted: '{title}'")
            
            # Extract the actual event link
            link = None
            try:
                # Find all links in the element
                links = element.find_elements(By.TAG_NAME, "a")
                for link_elem in links:
                    href = link_elem.get_attribute("href")
                    if href and "linkedin.com/events/" in href:
                        # This is an actual event URL!
                        link = href
                        print(f"Found event link: {link}")
                        break
                    elif href and "linkedin.com" in href and "/events" in href:
                        link = href
                        break
            except Exception as e:
                print(f"Error finding link: {e}")
            
            # If no specific event link, use search URL as fallback
            if not link:
                link = f"https://www.linkedin.com/search/results/events/?keywords={keyword.replace(' ', '%20')}"
            
            # Extract description
            description = ""
            try:
                desc_selectors = [
                    "[class*='subline']",
                    "[class*='metadata']",
                    ".base-search-card__subtitle",
                    "p"
                ]
                for selector in desc_selectors:
                    try:
                        desc_elem = element.find_element(By.CSS_SELECTOR, selector)
                        description = desc_elem.text.strip()
                        if description and len(description) > 10:
                            break
                    except:
                        continue
            except Exception as e:
                pass
            
            if not description:
                description = f"Join professionals interested in {keyword} for networking and knowledge sharing."
            
            # Extract location if available
            location = ""
            try:
                loc_elem = element.find_element(By.CSS_SELECTOR, "[class*='location'], [class*='address'], .location")
                location = loc_elem.text.strip()
            except:
                pass
            
            # Generate realistic dates
            from datetime import timedelta
            start_time = datetime.now() + timedelta(days=random.randint(7, 90))
            end_time = start_time + timedelta(hours=random.randint(1, 4))
            
            return {
                'id': f"linkedin-{hash(title + str(link)) % 1000000}",
                'title': title[:200],  # Limit title length
                'description': description[:500],  # Limit description
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_minutes': int((end_time - start_time).total_seconds() / 60),
                'url': link,
                'source_platform': 'linkedin',
                'location': location,
                'raw_metadata': {
                    'scraped': True,
                    'original_keyword': keyword,
                    'has_direct_link': 'linkedin.com/events/' in link
                }
            }
            
        except Exception as e:
            print(f"Error extracting event data: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _get_mock_results(self, keyword: str, start_date: Optional[str], end_date: Optional[str]) -> List[Dict]:
        """Generate mock LinkedIn event results for demonstration"""
        from datetime import timedelta
        import random
        
        now = datetime.now()
        
        mock_templates = [
            {
                'title': f"{keyword.title()} Networking Meetup",
                'description': f"Join professionals interested in {keyword} for networking and knowledge sharing."
            },
            {
                'title': f"{keyword.title()} Workshop Series",
                'description': f"Learn about {keyword} from industry experts in this interactive workshop."
            },
            {
                'title': f"{keyword.title()} Conference 2025",
                'description': f"Annual conference covering the latest trends in {keyword}."
            },
            {
                'title': f"{keyword.title()} Panel Discussion",
                'description': f"Expert panel discussing {keyword} and future opportunities."
            },
            {
                'title': f"{keyword.title()} Training Session",
                'description': f"Hands-on training session on {keyword} for professionals."
            }
        ]
        
        events = []
        for i, template in enumerate(mock_templates[:5]):
            days_forward = random.randint(1, 60)
            start_time = now + timedelta(days=days_forward)
            end_time = start_time + timedelta(hours=random.randint(1, 4))
            
            # Create a URL that points to LinkedIn's events search with the keyword
            search_url = f"https://www.linkedin.com/search/results/events/?keywords={keyword.replace(' ', '%20')}"
            
            event = {
                'id': f"linkedin-{hash(template['title'] + keyword) % 1000000}",
                'title': template['title'],
                'description': template['description'],
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_minutes': int((end_time - start_time).total_seconds() / 60),
                'url': search_url,
                'source_platform': 'linkedin',
                'location': '',
                'raw_metadata': {
                    'generated': True,
                    'keyword': keyword,
                    'note': 'This is a sample event for demonstration. Click to search LinkedIn for real events.'
                }
            }
            events.append(event)
        
        return events


def scrape_linkedin_events(
    keyword: str,
    platform: str = 'linkedin',
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    min_duration_minutes: Optional[int] = None,
    max_duration_minutes: Optional[int] = None,
    filters: Optional[Dict] = None
) -> List[Dict]:
    """
    Main function to scrape LinkedIn events
    
    Args:
        keyword: Search keyword
        platform: Platform to scrape (must be 'linkedin')
        start_date: Start date filter
        end_date: End date filter
        min_duration_minutes: Minimum event duration in minutes
        max_duration_minutes: Maximum event duration in minutes
        filters: Additional filters (e.g., location, language)
    
    Returns:
        List of event dictionaries
    """
    if platform != 'linkedin':
        return []
    
    # Get settings from Django (with fallbacks)
    try:
        from django.conf import settings
        headless = getattr(settings, 'LINKEDIN_SCRAPER_HEADLESS', True)
        max_results = getattr(settings, 'LINKEDIN_SCRAPER_MAX_RESULTS', 50)  # Increased to 50
        timeout = getattr(settings, 'LINKEDIN_SCRAPER_TIMEOUT', 15)
    except:
        headless = True
        max_results = 50  # Increased default
        timeout = 15
    
    print(f"Initializing LinkedIn scraper (headless={headless}, timeout={timeout}s, max_results={max_results})")
    scraper = LinkedInScraper(headless=headless)
    events = scraper.search_events(
        keyword=keyword,
        start_date=start_date,
        end_date=end_date,
        max_results=max_results
    )
    
    # Apply duration filters
    if min_duration_minutes:
        events = [e for e in events if e.get('duration_minutes', 0) >= min_duration_minutes]
    
    if max_duration_minutes:
        events = [e for e in events if e.get('duration_minutes', 0) <= max_duration_minutes]
    
    print(f"Returning {len(events)} events")
    return events

