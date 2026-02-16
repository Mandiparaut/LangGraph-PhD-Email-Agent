"""
Web Scraper for Professor Information
======================================
This module uses Selenium to scrape Dr. Michael Zhang's academic information
from Google Scholar and SMU website.

Why Selenium? Google Scholar blocks simple requests, so we need a real browser.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time


def setup_driver():
    """
    Set up Selenium WebDriver with Chrome
    
    This automatically downloads and sets up the Chrome driver
    """
    options = webdriver.ChromeOptions()
    
    # Run in headless mode (no browser window) - remove this line to see the browser
    # options.add_argument('--headless')
    
    # Disable GPU (helps with headless mode)
    options.add_argument('--disable-gpu')
    
    # Disable notifications
    options.add_argument('--disable-notifications')
    
    # Set user agent to avoid detection
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    # Create driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    return driver


def scrape_google_scholar(professor_name="Michael Zhang", affiliation="Saint Mary's University"):
    """
    Scrape Google Scholar for professor's publications and info
    
    Args:
        professor_name: Name of the professor
        affiliation: University affiliation
    
    Returns:
        dict with professor information
    """
    driver = setup_driver()
    
    try:
        # Search Google Scholar
        search_url = f"https://scholar.google.com/scholar?q={professor_name.replace(' ', '+')}+{affiliation.replace(' ', '+')}"
        driver.get(search_url)
        
        # Wait for results to load
        time.sleep(3)
        
        # Try to find the professor's profile link
        # Look for "User profiles for Michael Zhang"
        try:
            profile_link = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "User profiles"))
            )
            profile_link.click()
            time.sleep(2)
            
            # Now we're on the profiles page, click on the right profile
            profiles = driver.find_elements(By.CLASS_NAME, "gs_ai_name")
            
            for profile in profiles:
                if affiliation.lower() in profile.text.lower():
                    profile.click()
                    time.sleep(2)
                    break
        except:
            print("Could not find profile link, trying direct search...")
        
        # Scrape information from the current page
        info = {
            "name": professor_name,
            "affiliation": affiliation,
            "publications": [],
            "research_interests": []
        }
        
        # Try to get research interests
        try:
            interests_elements = driver.find_elements(By.CLASS_NAME, "gsc_prf_inta")
            info["research_interests"] = [elem.text for elem in interests_elements if elem.text]
        except:
            pass
        
        # Try to get some publications
        try:
            # Get publication titles
            pub_elements = driver.find_elements(By.CLASS_NAME, "gsc_a_at")[:5]  # Top 5 publications
            info["publications"] = [elem.text for elem in pub_elements if elem.text]
        except:
            # If we're not on profile page, try to get from search results
            try:
                result_titles = driver.find_elements(By.CLASS_NAME, "gs_rt")[:5]
                info["publications"] = [elem.text for elem in result_titles if elem.text]
            except:
                pass
        
        return info
        
    except Exception as e:
        print(f"Error scraping Google Scholar: {e}")
        return {
            "name": professor_name,
            "affiliation": affiliation,
            "publications": [],
            "research_interests": [],
            "error": str(e)
        }
    
    finally:
        driver.quit()


def scrape_smu_website():
    """
    Scrape Dr. Michael Zhang's information from SMU website
    
    Returns:
        dict with professor information
    """
    driver = setup_driver()
    
    try:
        # SMU faculty page (you'll need to find the exact URL)
        # This is a placeholder - you should find Dr. Zhang's actual faculty page
        url = "https://www.smu.ca/academics/sobey/faculty-and-staff.html"
        driver.get(url)
        
        # Wait for page to load
        time.sleep(3)
        
        # Search for Michael Zhang on the page
        page_text = driver.find_element(By.TAG_NAME, "body").text
        
        info = {
            "source": "SMU Website",
            "url": url,
            "bio": ""
        }
        
        # Try to find specific information
        # This is simplified - you'd need to inspect the actual page structure
        if "Michael Zhang" in page_text or "Zhang" in page_text:
            # Extract relevant sections
            # You'd need to customize this based on the actual website structure
            info["bio"] = "Found on SMU website"
        
        return info
        
    except Exception as e:
        print(f"Error scraping SMU website: {e}")
        return {
            "source": "SMU Website",
            "error": str(e)
        }
    
    finally:
        driver.quit()


def get_professor_info():
    """
    Main function to gather all professor information
    
    Returns:
        Complete professor information from all sources
    """
    print("🔍 Starting web scraping...")
    
    # Scrape Google Scholar
    print("Scraping Google Scholar...")
    scholar_info = scrape_google_scholar()
    
    # Scrape SMU website
    print("Scraping SMU website...")
    smu_info = scrape_smu_website()
    
    # Combine information
    combined_info = {
        "name": "Dr. Michael Zhang",
        "affiliation": "Saint Mary's University - Sobey School of Business",
        "google_scholar": scholar_info,
        "smu_website": smu_info
    }
    
    return combined_info


def format_professor_info(info):
    """
    Format the scraped information into a readable string
    
    Args:
        info: Dictionary with professor information
    
    Returns:
        Formatted string
    """
    output = f"Professor Information:\n"
    output += f"Name: {info['name']}\n"
    output += f"Affiliation: {info['affiliation']}\n\n"
    
    # Google Scholar info
    if info['google_scholar'].get('research_interests'):
        output += "Research Interests:\n"
        for interest in info['google_scholar']['research_interests']:
            output += f"  - {interest}\n"
        output += "\n"
    
    # Publications
    if info['google_scholar'].get('publications'):
        output += "Notable Publications:\n"
        for i, pub in enumerate(info['google_scholar']['publications'], 1):
            output += f"  {i}. {pub}\n"
        output += "\n"
    
    return output


# Test the scraper
if __name__ == "__main__":
    print("Testing web scraper...")
    print("=" * 70)
    
    info = get_professor_info()
    formatted = format_professor_info(info)
    
    print(formatted)
    
    print("=" * 70)
    print("Scraping complete!")