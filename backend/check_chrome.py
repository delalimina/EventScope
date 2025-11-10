"""
Check if Chrome and ChromeDriver are properly installed for LinkedIn scraping
"""

import sys
import subprocess
from pathlib import Path

def check_chrome_installed():
    """Check if Chrome browser is installed"""
    possible_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Users\{}\AppData\Local\Google\Chrome\Application\chrome.exe".format(Path.home().name),
    ]
    
    for path in possible_paths:
        if Path(path).exists():
            print(f"[OK] Chrome found at: {path}")
            return path
    
    print("[ERROR] Chrome not found. Please install Google Chrome.")
    print("\nDownload from: https://www.google.com/chrome/")
    return None

def check_chromedriver():
    """Check if ChromeDriver is accessible"""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager
        
        print("\nChecking ChromeDriver...")
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        # Try to install and use ChromeDriver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.get("https://www.google.com")
        driver.quit()
        print("[OK] ChromeDriver is working correctly!")
        return True
    except Exception as e:
        print(f"[ERROR] ChromeDriver error: {e}")
        return False

def main():
    print("=" * 60)
    print("EventScope Chrome Installation Checker")
    print("=" * 60)
    
    # Check Chrome
    chrome_path = check_chrome_installed()
    
    if chrome_path:
        # Check ChromeDriver
        if check_chromedriver():
            print("\n" + "=" * 60)
            print("[SUCCESS] Everything is set up correctly!")
            print("Your LinkedIn scraper should work now.")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("[WARNING] ChromeDriver setup issues")
            print("\nTry installing ChromeDriver manually:")
            print("1. Download from: https://googlechromelabs.github.io/chrome-for-testing/")
            print("2. Extract chromedriver.exe")
            print("3. Add to PATH or put in backend directory")
            print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("SETUP REQUIRED")
        print("=" * 60)
        print("\nTo enable real LinkedIn searches, you need to:")
        print("1. Install Google Chrome: https://www.google.com/chrome/")
        print("2. Run this check again: python check_chrome.py")
        print("\nAfter Chrome is installed, the scraper will work automatically.")
        print("=" * 60)

if __name__ == "__main__":
    main()

