import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent
import time
import re
from typing import List, Optional
from models import Product
from config import Config

class AmazonScraper:
    def __init__(self):
        self.config = Config()
        self.ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.ua.random
        })
        
    def _setup_driver(self):
        """Setup Selenium WebDriver with automatic ChromeDriver management"""
        options = Options()
        if self.config.HEADLESS_BROWSER:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument(f'--user-agent={self.ua.random}')
        
        # Automatically download and setup ChromeDriver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.implicitly_wait(self.config.IMPLICIT_WAIT)
        return driver
        
    def search_products(self, query: str, max_results: int = 5) -> List[Product]:
        """Search for products on Amazon"""
        products = []
        driver = None
        
        try:
            print(f"Setting up browser...")
            driver = self._setup_driver()
            
            search_url = f"{self.config.AMAZON_BASE_URL}/s?k={query.replace(' ', '+')}"
            print(f"Searching: {search_url}")
            driver.get(search_url)
            
            # Wait for page to load
            time.sleep(3)
            
            # Try multiple container selectors
            container_selectors = [
                '[data-component-type="s-search-result"]',
                '.s-result-item',
                '[data-asin]',
                '.s-search-result'
            ]
            
            product_containers = []
            for selector in container_selectors:
                try:
                    containers = driver.find_elements(By.CSS_SELECTOR, selector)
                    if containers:
                        product_containers = containers
                        print(f"Found {len(containers)} products using selector: {selector}")
                        break
                except:
                    continue
            
            if not product_containers:
                print("No product containers found. Amazon may have changed their structure.")
                # Save page source for debugging
                with open('debug_page.html', 'w', encoding='utf-8') as f:
                    f.write(driver.page_source)
                print("Saved page source to debug_page.html for inspection")
                return products
            
            print(f"Processing {min(len(product_containers), max_results)} products...")
            
            for i, container in enumerate(product_containers[:max_results]):
                try:
                    product = self._extract_product_info(container)
                    if product:
                        products.append(product)
                        print(f"✓ Extracted: {product.title[:50]}... - ${product.price}")
                        print(f"   Rating: {product.rating}/5 | Reviews: {product.review_count} | Prime: {product.prime_eligible}")
                    else:
                        print(f"✗ Failed to extract product {i+1}")
                except Exception as e:
                    print(f"✗ Error processing product {i+1}: {e}")
                    
        except Exception as e:
            print(f"Error scraping Amazon: {e}")
        finally:
            if driver:
                driver.quit()
                
        print(f"Successfully extracted {len(products)} products")
        return products
    
    def _extract_product_info(self, container) -> Optional[Product]:
        """Extract product information from container element"""
        try:
            # Title - try multiple selectors
            title = self._extract_title(container)
            if not title:
                return None
            
            # URL
            url = self._extract_url(container)
            if not url:
                return None
                
            # Price
            price = self._extract_price(container)
            if not price:
                return None
                
            # Rating and reviews
            rating, review_count = self._extract_rating_info(container)
            
            # Image
            image_url = self._extract_image(container)
                
            # Prime eligibility
            prime_eligible = self._check_prime_eligible(container)
            
            return Product(
                title=title,
                price=price,
                rating=rating,
                review_count=review_count,
                url=url,
                image_url=image_url,
                prime_eligible=prime_eligible
            )
            
        except Exception as e:
            print(f"Error extracting product info: {e}")
            return None
    
    def _extract_title(self, container) -> Optional[str]:
        """Extract product title with multiple fallback selectors"""
        title_selectors = [
            'h2 a span',
            'h2 span',
            '[data-cy="title-recipe-title"]',
            '.s-size-mini .s-link-style a span',
            '.a-size-base-plus',
            '.a-size-base',
            'h2 a',
            '.s-link-style span'
        ]
        
        for selector in title_selectors:
            try:
                title_elem = container.find_element(By.CSS_SELECTOR, selector)
                title = title_elem.text.strip()
                if title and len(title) > 5:  # Valid title should be longer than 5 chars
                    return title
            except:
                continue
        return None
    
    def _extract_url(self, container) -> Optional[str]:
        """Extract product URL with multiple fallback selectors"""
        url_selectors = [
            'h2 a',
            '.s-link-style',
            'a[href*="/dp/"]',
            'a[href*="/gp/product/"]'
        ]
        
        for selector in url_selectors:
            try:
                url_elem = container.find_element(By.CSS_SELECTOR, selector)
                href = url_elem.get_attribute('href')
                if href:
                    if href.startswith('http'):
                        return href
                    else:
                        return self.config.AMAZON_BASE_URL + href
            except:
                continue
        return None
    
    def _extract_image(self, container) -> Optional[str]:
        """Extract product image URL"""
        try:
            img_elem = container.find_element(By.CSS_SELECTOR, 'img')
            return img_elem.get_attribute('src')
        except:
            return None
    
    def _extract_price(self, container) -> Optional[float]:
        """Extract price from product container with multiple fallback selectors"""
        price_selectors = [
            '.a-price-whole',
            '.a-offscreen',
            '.a-price .a-offscreen',
            '.a-price-symbol + .a-price-whole',
            '.a-price-range .a-offscreen',
            '.a-price .a-price-whole',
            '[data-a-color="price"] .a-offscreen',
            '.a-price-symbol',
            '.a-price'
        ]
        
        for selector in price_selectors:
            try:
                price_elem = container.find_element(By.CSS_SELECTOR, selector)
                price_text = price_elem.text.strip()
                
                # Clean and extract numeric value
                price_text = price_text.replace('$', '').replace(',', '').replace('£', '').replace('€', '')
                price_match = re.search(r'(\d+\.?\d*)', price_text)
                
                if price_match:
                    price_value = float(price_match.group(1))
                    if 1 <= price_value <= 50000:  # Reasonable price range
                        return price_value
            except:
                continue
                
        return None
    
    def _extract_rating_info(self, container) -> tuple[float, int]:
        """Extract rating and review count with multiple fallback selectors"""
        rating = 0.0
        review_count = 0
        
        # Rating selectors
        rating_selectors = [
            '.a-icon-alt',
            '[aria-label*="stars"]',
            '.a-star-mini .a-icon-alt',
            '.a-icon-star .a-icon-alt',
            '.a-icon-star-small .a-icon-alt'
        ]
        
        for selector in rating_selectors:
            try:
                rating_elem = container.find_element(By.CSS_SELECTOR, selector)
                rating_text = rating_elem.get_attribute('textContent') or rating_elem.text
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    rating_val = float(rating_match.group(1))
                    if 0 <= rating_val <= 5:  # Valid rating range
                        rating = rating_val
                        break
            except:
                continue
                
        # Review count selectors - more comprehensive
        review_selectors = [
            'a[href*="#customerReviews"]',
            'a[href*="customerReviews"]',
            '.a-size-base',
            '[aria-label*="reviews"]',
            '.a-link-normal',
            'span[aria-label*="stars"]',
            '.a-icon-row a',
            '.a-spacing-top-micro span'
        ]
        
        for selector in review_selectors:
            try:
                review_elem = container.find_element(By.CSS_SELECTOR, selector)
                review_text = review_elem.text.strip()
                
                # Look for various patterns
                patterns = [
                    r'(\d{1,3}(?:,\d{3})*)\s*(?:customer\s*)?reviews?',  # "1,234 reviews"
                    r'\((\d{1,3}(?:,\d{3})*)\)',  # "(1,234)"
                    r'(\d{1,3}(?:,\d{3})*)',  # Just numbers
                ]
                
                for pattern in patterns:
                    review_match = re.search(pattern, review_text.lower().replace(',', ''))
                    if review_match:
                        count = int(review_match.group(1).replace(',', ''))
                        if 1 <= count <= 1000000:  # Reasonable range
                            review_count = count
                            break
                
                if review_count > 0:
                    break
                    
            except:
                continue
        
        # If still no reviews found, try getting from aria-label
        if review_count == 0:
            try:
                # Look for aria-label with review info
                review_elements = container.find_elements(By.CSS_SELECTOR, '[aria-label]')
                for elem in review_elements:
                    aria_label = elem.get_attribute('aria-label') or ''
                    review_match = re.search(r'(\d{1,3}(?:,\d{3})*)\s*(?:customer\s*)?reviews?', aria_label.lower())
                    if review_match:
                        review_count = int(review_match.group(1).replace(',', ''))
                        break
            except:
                pass
            
        return rating, review_count
    
    def _check_prime_eligible(self, container) -> bool:
        """Check if product is Prime eligible with multiple selectors"""
        prime_selectors = [
            '[aria-label*="Prime"]',
            '.a-icon-prime',
            '[alt*="Prime"]',
            '.s-prime',
            '.a-color-secondary[aria-label*="Prime"]'
        ]
        
        for selector in prime_selectors:
            try:
                container.find_element(By.CSS_SELECTOR, selector)
                return True
            except:
                continue
        return False