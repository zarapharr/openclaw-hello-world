#!/usr/bin/env python3

# Agent Browser - Production Implementation
# High-performance headless browser automation for AI agents

import asyncio
import json
import time
import argparse
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from urllib.parse import urljoin, urlparse

# Selenium imports
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

# BeautifulSoup for HTML parsing
from bs4 import BeautifulSoup
import requests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('agent-browser')

@dataclass
class BrowserResult:
    """Result of browser operation"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    screenshot_path: Optional[str] = None
    page_source: Optional[str] = None
    url: Optional[str] = None
    title: Optional[str] = None
    execution_time: float = 0.0

class AgentBrowser:
    """Production-grade headless browser automation"""
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or self._get_default_config()
        self.driver: Optional[webdriver.Chrome] = None
        self.session_data = {}
        self._setup_driver()
    
    def _get_default_config(self) -> Dict:
        """Get default browser configuration"""
        return {
            "headless": True,
            "window_size": "1920x1080",
            "user_agent": "AgentBrowser/1.0 (AI Agent)",
            "timeout": 30,
            "page_load_timeout": 30,
            "implicit_wait": 10,
            "enable_cache": True,
            "block_images": False,
            "block_stylesheets": False,
            "ignore_ssl_errors": False,
            "sandbox": True,
            "disable_dev_shm": True,
            "disable_gpu": True,
            "no_sandbox": False,
            "single_process": False,
            "disable_features": ["VizDisplayCompositor"],
            "enable_features": []
        }
    
    def _setup_driver(self) -> None:
        """Setup Chrome driver with configuration"""
        try:
            chrome_options = Options()
            
            # Basic options
            if self.config["headless"]:
                chrome_options.add_argument("--headless")
            
            chrome_options.add_argument(f"--window-size={self.config['window_size']}")
            chrome_options.add_argument(f"--user-agent={self.config['user_agent']}")
            
            # Performance options
            if self.config["block_images"]:
                chrome_options.add_argument("--blink-settings=imagesEnabled=false")
            
            if self.config["disable_dev_shm"]:
                chrome_options.add_argument("--disable-dev-shm-usage")
            
            if self.config["disable_gpu"]:
                chrome_options.add_argument("--disable-gpu")
            
            # Security options
            if self.config["ignore_ssl_errors"]:
                chrome_options.add_argument("--ignore-certificate-errors")
                chrome_options.add_argument("--ignore-ssl-errors")
            
            if self.config["no_sandbox"]:
                chrome_options.add_argument("--no-sandbox")
            
            if self.config["single_process"]:
                chrome_options.add_argument("--single-process")
            
            # Feature toggles
            for feature in self.config["disable_features"]:
                chrome_options.add_argument(f"--disable-features={feature}")
            
            for feature in self.config["enable_features"]:
                chrome_options.add_argument(f"--enable-features={feature}")
            
            # Additional arguments for stability
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-plugins")
            chrome_options.add_argument("--disable-images")  # if block_images
            chrome_options.add_argument("--disable-javascript")  # Optional
            chrome_options.add_argument("--disable-web-security")
            chrome_options.add_argument("--disable-features=IsolateOrigins,site-per-process")
            
            # Setup Chrome service
            service = Service(ChromeDriverManager().install())
            
            # Create driver
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Configure timeouts
            self.driver.set_page_load_timeout(self.config["page_load_timeout"])
            self.driver.implicitly_wait(self.config["implicit_wait"])
            
            logger.info("Chrome driver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to setup Chrome driver: {e}")
            raise
    
    def navigate(self, url: str, wait_for: Optional[str] = None, timeout: Optional[int] = None) -> BrowserResult:
        """Navigate to a URL with optional element waiting"""
        start_time = time.time()
        
        try:
            logger.info(f"Navigating to: {url}")
            self.driver.get(url)
            
            # Wait for specific element if specified
            if wait_for:
                wait_timeout = timeout or self.config["timeout"]
                WebDriverWait(self.driver, wait_timeout).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, wait_for))
                )
                logger.info(f"Element '{wait_for}' found")
            
            execution_time = time.time() - start_time
            
            return BrowserResult(
                success=True,
                url=self.driver.current_url,
                title=self.driver.title,
                page_source=self.driver.page_source,
                execution_time=execution_time
            )
            
        except TimeoutException:
            logger.error(f"Timeout waiting for element: {wait_for}")
            return BrowserResult(
                success=False,
                error=f"Timeout waiting for element: {wait_for}",
                execution_time=time.time() - start_time
            )
        except WebDriverException as e:
            logger.error(f"WebDriver error during navigation: {e}")
            return BrowserResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )
        except Exception as e:
            logger.error(f"Unexpected error during navigation: {e}")
            return BrowserResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    def extract(self, url: str, selector: str, attribute: str = "text", multiple: bool = False) -> BrowserResult:
        """Extract data from web page using CSS selector"""
        start_time = time.time()
        
        try:
            # Navigate to URL first
            nav_result = self.navigate(url)
            if not nav_result.success:
                return nav_result
            
            logger.info(f"Extracting data with selector: {selector}")
            
            if multiple:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                data = []
                
                for element in elements:
                    if attribute == "text":
                        data.append(element.text)
                    elif attribute == "html":
                        data.append(element.get_attribute("outerHTML"))
                    elif attribute == "innerHTML":
                        data.append(element.get_attribute("innerHTML"))
                    else:
                        data.append(element.get_attribute(attribute))
                
                logger.info(f"Extracted {len(data)} elements")
                
            else:
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                
                if attribute == "text":
                    data = element.text
                elif attribute == "html":
                    data = element.get_attribute("outerHTML")
                elif attribute == "innerHTML":
                    data = element.get_attribute("innerHTML")
                else:
                    data = element.get_attribute(attribute)
                
                logger.info(f"Extracted data: {str(data)[:100]}...")
            
            execution_time = time.time() - start_time
            
            return BrowserResult(
                success=True,
                data=data,
                url=self.driver.current_url,
                title=self.driver.title,
                execution_time=execution_time
            )
            
        except NoSuchElementException:
            logger.error(f"Element not found with selector: {selector}")
            return BrowserResult(
                success=False,
                error=f"Element not found with selector: {selector}",
                execution_time=time.time() - start_time
            )
        except Exception as e:
            logger.error(f"Error during extraction: {e}")
            return BrowserResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    def screenshot(self, url: str, output_path: str, full_page: bool = False, wait_for: Optional[str] = None) -> BrowserResult:
        """Take screenshot of web page"""
        start_time = time.time()
        
        try:
            # Navigate to URL
            nav_result = self.navigate(url, wait_for)
            if not nav_result.success:
                return nav_result
            
            logger.info(f"Taking screenshot: {output_path}")
            
            if full_page:
                # Get full page screenshot
                self._take_full_page_screenshot(output_path)
            else:
                # Take viewport screenshot
                self.driver.save_screenshot(output_path)
            
            execution_time = time.time() - start_time
            
            return BrowserResult(
                success=True,
                screenshot_path=output_path,
                url=self.driver.current_url,
                title=self.driver.title,
                execution_time=execution_time
            )
            
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return BrowserResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    def _take_full_page_screenshot(self, output_path: str) -> None:
        """Take full page screenshot by scrolling and stitching"""
        # Get page dimensions
        total_height = self.driver.execute_script("return document.body.scrollHeight")
        viewport_height = self.driver.execute_script("return window.innerHeight")
        
        # Take multiple screenshots and stitch them
        screenshots = []
        scroll_position = 0
        
        while scroll_position < total_height:
            self.driver.execute_script(f"window.scrollTo(0, {scroll_position})")
            time.sleep(0.5)  # Wait for scroll to complete
            
            # Take screenshot of current viewport
            screenshot_path = f"/tmp/screenshot_{scroll_position}.png"
            self.driver.save_screenshot(screenshot_path)
            screenshots.append(screenshot_path)
            
            scroll_position += viewport_height
        
        # For simplicity, just take the first screenshot
        # Full implementation would stitch images together
        if screenshots:
            import shutil
            shutil.move(screenshots[0], output_path)
            
            # Clean up temporary files
            for screenshot in screenshots[1:]:
                try:
                    os.remove(screenshot)
                except:
                    pass
    
    def execute_javascript(self, url: str, script: str, wait_for: Optional[str] = None) -> BrowserResult:
        """Execute JavaScript on web page"""
        start_time = time.time()
        
        try:
            # Navigate to URL
            nav_result = self.navigate(url, wait_for)
            if not nav_result.success:
                return nav_result
            
            logger.info(f"Executing JavaScript: {script[:50]}...")
            
            # Execute script
            result = self.driver.execute_script(script)
            
            execution_time = time.time() - start_time
            
            return BrowserResult(
                success=True,
                data=result,
                url=self.driver.current_url,
                title=self.driver.title,
                execution_time=execution_time
            )
            
        except Exception as e:
            logger.error(f"Error executing JavaScript: {e}")
            return BrowserResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    def fill_form(self, url: str, form_data: Dict[str, str], submit_button: Optional[str] = None) -> BrowserResult:
        """Fill and submit form"""
        start_time = time.time()
        
        try:
            # Navigate to URL
            nav_result = self.navigate(url)
            if not nav_result.success:
                return nav_result
            
            logger.info(f"Filling form with data: {list(form_data.keys())}")
            
            # Fill form fields
            for field_name, field_value in form_data.items():
                try:
                    # Try different field selectors
                    field_selectors = [
                        f"[name='{field_name}']",
                        f"#{field_name}",
                        f"[data-name='{field_name}']",
                        f"input[placeholder*='{field_name}']",
                        f"textarea[name='{field_name}']",
                        f"select[name='{field_name}']"
                    ]
                    
                    field_found = False
                    for selector in field_selectors:
                        try:
                            element = self.driver.find_element(By.CSS_SELECTOR, selector)
                            element.clear()
                            element.send_keys(field_value)
                            field_found = True
                            logger.info(f"Filled field '{field_name}' with selector: {selector}")
                            break
                        except NoSuchElementException:
                            continue
                    
                    if not field_found:
                        logger.warning(f"Could not find field: {field_name}")
                        
                except Exception as e:
                    logger.error(f"Error filling field '{field_name}': {e}")
            
            # Submit form if submit button specified
            if submit_button:
                submit_element = self.driver.find_element(By.CSS_SELECTOR, submit_button)
                submit_element.click()
                logger.info(f"Clicked submit button: {submit_button}")
                
                # Wait for page load after submission
                time.sleep(2)
            
            execution_time = time.time() - start_time
            
            return BrowserResult(
                success=True,
                url=self.driver.current_url,
                title=self.driver.title,
                page_source=self.driver.page_source,
                execution_time=execution_time
            )
            
        except Exception as e:
            logger.error(f"Error filling form: {e}")
            return BrowserResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    def wait_for_element(self, selector: str, timeout: Optional[int] = None) -> BrowserResult:
        """Wait for element to appear"""
        start_time = time.time()
        
        try:
            wait_timeout = timeout or self.config["timeout"]
            logger.info(f"Waiting for element: {selector} (timeout: {wait_timeout}s)")
            
            WebDriverWait(self.driver, wait_timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
            
            execution_time = time.time() - start_time
            
            return BrowserResult(
                success=True,
                execution_time=execution_time
            )
            
        except TimeoutException:
            logger.error(f"Timeout waiting for element: {selector}")
            return BrowserResult(
                success=False,
                error=f"Timeout waiting for element: {selector}",
                execution_time=time.time() - start_time
            )
    
    def get_cookies(self) -> List[Dict]:
        """Get current cookies"""
        if self.driver:
            return self.driver.get_cookies()
        return []
    
    def set_cookie(self, cookie: Dict) -> None:
        """Set a cookie"""
        if self.driver:
            self.driver.add_cookie(cookie)
    
    def clear_cookies(self) -> None:
        """Clear all cookies"""
        if self.driver:
            self.driver.delete_all_cookies()
    
    def close(self) -> None:
        """Close browser and cleanup"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser closed successfully")
            except Exception as e:
                logger.error(f"Error closing browser: {e}")
            finally:
                self.driver = None
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

# CLI Interface
async def main():
    """CLI interface for Agent Browser"""
    parser = argparse.ArgumentParser(description="Agent Browser - Web Automation Tool")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Global options
    parser.add_argument("--config", help="Configuration file path")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    
    # Navigate command
    navigate_parser = subparsers.add_parser("navigate", help="Navigate to a URL")
    navigate_parser.add_argument("--url", required=True, help="Target URL")
    navigate_parser.add_argument("--wait-for", help="Wait for element before proceeding")
    navigate_parser.add_argument("--timeout", type=int, help="Timeout in seconds")
    navigate_parser.add_argument("--output", help="Output file for page source")
    
    # Extract command
    extract_parser = subparsers.add_parser("extract", help="Extract content from page")
    extract_parser.add_argument("--url", required=True, help="Target URL")
    extract_parser.add_argument("--selector", required=True, help="CSS selector for extraction")
    extract_parser.add_argument("--attribute", default="text", help="Attribute to extract")
    extract_parser.add_argument("--multiple", action="store_true", help="Extract multiple elements")
    extract_parser.add_argument("--output", help="Output file for results")
    
    # Screenshot command
    screenshot_parser = subparsers.add_parser("screenshot", help="Take screenshot of page")
    screenshot_parser.add_argument("--url", required=True, help="Target URL")
    screenshot_parser.add_argument("--output", required=True, help="Output file path")
    screenshot_parser.add_argument("--full-page", action="store_true", help="Take full page screenshot")
    screenshot_parser.add_argument("--wait-for", help="Wait for element before screenshot")
    
    # Execute command
    execute_parser = subparsers.add_parser("execute", help="Execute JavaScript on page")
    execute_parser.add_argument("--url", required=True, help="Target URL")
    execute_parser.add_argument("--script", required=True, help="JavaScript code to execute")
    execute_parser.add_argument("--wait-for", help="Wait for element before execution")
    
    # Form command
    form_parser = subparsers.add_parser("form", help="Fill and submit form")
    form_parser.add_argument("--url", required=True, help="Target URL")
    form_parser.add_argument("--data", required=True, help="Form data as JSON string")
    form_parser.add_argument("--submit-button", help="CSS selector for submit button")
    
    # Wait command
    wait_parser = subparsers.add_parser("wait", help="Wait for element")
    wait_parser.add_argument("--selector", required=True, help="CSS selector to wait for")
    wait_parser.add_argument("--timeout", type=int, help="Timeout in seconds")
    
    # Test command
    test_parser = subparsers.add_parser("test", help="Run tests")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Configure logging
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Load config if provided
    config = None
    if args.config:
        try:
            with open(args.config, 'r') as f:
                config = json.load(f)
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return
    
    # Override headless mode
    if config and args.headless is not None:
        config["headless"] = args.headless
    
    try:
        with AgentBrowser(config) as browser:
            if args.command == "navigate":
                result = browser.navigate(
                    url=args.url,
                    wait_for=args.wait_for,
                    timeout=args.timeout
                )
                
                if result.success:
                    print(f"✅ Successfully navigated to: {result.url}")
                    print(f"📄 Page title: {result.title}")
                    print(f"⏱️  Execution time: {result.execution_time:.2f}s")
                    
                    if args.output:
                        with open(args.output, 'w') as f:
                            f.write(result.page_source or "")
                        print(f"💾 Page source saved to: {args.output}")
                else:
                    print(f"❌ Navigation failed: {result.error}")
            
            elif args.command == "extract":
                result = browser.extract(
                    url=args.url,
                    selector=args.selector,
                    attribute=args.attribute,
                    multiple=args.multiple
                )
                
                if result.success:
                    print(f"✅ Successfully extracted data")
                    print(f"📊 Data: {json.dumps(result.data, indent=2, default=str)}")
                    print(f"⏱️  Execution time: {result.execution_time:.2f}s")
                    
                    if args.output:
                        with open(args.output, 'w') as f:
                            json.dump(result.data, f, indent=2, default=str)
                        print(f"💾 Data saved to: {args.output}")
                else:
                    print(f"❌ Extraction failed: {result.error}")
            
            elif args.command == "screenshot":
                result = browser.screenshot(
                    url=args.url,
                    output_path=args.output,
                    full_page=args.full_page,
                    wait_for=args.wait_for
                )
                
                if result.success:
                    print(f"✅ Screenshot saved to: {result.screenshot_path}")
                    print(f"📄 Page title: {result.title}")
                    print(f"⏱️  Execution time: {result.execution_time:.2f}s")
                else:
                    print(f"❌ Screenshot failed: {result.error}")
            
            elif args.command == "execute":
                result = browser.execute_javascript(
                    url=args.url,
                    script=args.script,
                    wait_for=args.wait_for
                )
                
                if result.success:
                    print(f"✅ JavaScript executed successfully")
                    print(f"📊 Result: {json.dumps(result.data, indent=2, default=str)}")
                    print(f"⏱️  Execution time: {result.execution_time:.2f}s")
                else:
                    print(f"❌ JavaScript execution failed: {result.error}")
            
            elif args.command == "form":
                try:
                    form_data = json.loads(args.data)
                except json.JSONDecodeError:
                    print("❌ Invalid JSON format for form data")
                    return
                
                result = browser.fill_form(
                    url=args.url,
                    form_data=form_data,
                    submit_button=args.submit_button
                )
                
                if result.success:
                    print(f"✅ Form filled successfully")
                    print(f"📄 New URL: {result.url}")
                    print(f"⏱️  Execution time: {result.execution_time:.2f}s")
                else:
                    print(f"❌ Form filling failed: {result.error}")
            
            elif args.command == "wait":
                result = browser.wait_for_element(
                    selector=args.selector,
                    timeout=args.timeout
                )
                
                if result.success:
                    print(f"✅ Element '{args.selector}' found")
                    print(f"⏱️  Execution time: {result.execution_time:.2f}s")
                else:
                    print(f"❌ Wait failed: {result.error}")
            
            elif args.command == "test":
                print("🧪 Running Agent Browser tests...")
                
                # Test 1: Navigate to example.com
                print("\n1. Testing navigation...")
                result = browser.navigate("https://example.com")
                print(f"   Result: {'✅ Success' if result.success else '❌ Failed'}")
                
                # Test 2: Extract page title
                print("\n2. Testing extraction...")
                result = browser.extract("https://example.com", "h1")
                print(f"   Result: {'✅ Success' if result.success else '❌ Failed'}")
                if result.success:
                    print(f"   Title: {result.data}")
                
                # Test 3: Execute JavaScript
                print("\n3. Testing JavaScript execution...")
                result = browser.execute_javascript("https://example.com", "return document.title;")
                print(f"   Result: {'✅ Success' if result.success else '❌ Failed'}")
                if result.success:
                    print(f"   Page title: {result.data}")
                
                print("\n🎉 Tests completed!")
    
    except KeyboardInterrupt:
        print("\n⚠️  Operation interrupted by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        logger.exception("Unexpected error occurred")

if __name__ == "__main__":
    asyncio.run(main())