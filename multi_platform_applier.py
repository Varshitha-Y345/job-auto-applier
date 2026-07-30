"""
Multi-Platform Job Application System
Works with: Indeed India, LinkedIn, Naukri.com
Includes manual assistance mode for complex applications
"""

import os
import time
import json
import sqlite3
import random
from datetime import datetime
import PyPDF2
import re

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager


class ResumeParser:
    """Extract skills and information from resume"""
    
    def __init__(self, resume_path):
        self.resume_path = resume_path
        
    def parse_pdf(self):
        """Extract text from PDF resume"""
        try:
            with open(self.resume_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return text
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""
    
    def extract_skills(self, text):
        """Extract technical skills from resume text"""
        skill_keywords = [
            'python', 'java', 'javascript', 'react', 'node.js', 'angular', 'vue',
            'sql', 'mongodb', 'postgresql', 'mysql', 'docker', 'kubernetes',
            'aws', 'azure', 'gcp', 'git', 'ci/cd', 'jenkins', 'terraform',
            'machine learning', 'deep learning', 'ai', 'data analysis',
            'django', 'flask', 'spring boot', 'rest api', 'html', 'css',
            'android', 'ios', 'tensorflow', 'pytorch', 'c++', 'c#', 'go'
        ]
        
        text_lower = text.lower()
        found_skills = [skill.title() for skill in skill_keywords if skill in text_lower]
        return list(set(found_skills))
    
    def extract_email(self, text):
        """Extract email from resume"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None
    
    def extract_phone(self, text):
        """Extract phone number from resume"""
        phone_patterns = [
            r'\+91[-\s]?\d{10}',
            r'\d{10}',
            r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}'
        ]
        
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        return None
    
    def parse(self):
        """Main parsing function"""
        text = self.parse_pdf()
        
        if not text:
            print("⚠️  Could not extract text from resume")
            return None
        
        return {
            'skills': self.extract_skills(text),
            'email': self.extract_email(text),
            'phone': self.extract_phone(text),
            'raw_text': text
        }


class MultiPlatformApplier:
    """Apply to jobs on multiple platforms with semi-automation"""
    
    def __init__(self, credentials, resume_data, resume_path, config):
        self.credentials = credentials
        self.resume_data = resume_data
        self.resume_path = os.path.abspath(resume_path)
        self.config = config
        self.driver = None
        self.applications = []
    
    def setup_browser(self):
        """Initialize Chrome browser"""
        chrome_options = Options()
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print("✅ Browser initialized successfully")
            return True
        except Exception as e:
            print(f"❌ Error setting up browser: {e}")
            return False
    
    def human_delay(self, min_sec=2, max_sec=4):
        """Add random delay"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def check_browser_alive(self):
        """Check if browser is still running"""
        try:
            _ = self.driver.current_url
            return True
        except:
            print("\n❌ Browser window was closed!")
            print("   Please don't close the browser manually.")
            print("   Restarting browser...")
            self.setup_browser()
            return False
    
    def apply_linkedin(self, locations, max_per_location=3):
        """Apply to LinkedIn Easy Apply jobs"""
        print("\n" + "=" * 70)
        print("📍 LINKEDIN - Easy Apply Jobs")
        print("=" * 70)
        print("⚠️  DON'T CLOSE THE BROWSER WINDOW!")
        print("=" * 70)
        
        if not self.check_browser_alive():
            return
        
        # Login to LinkedIn
        print("🔐 Logging into LinkedIn...")
        try:
            self.driver.get("https://www.linkedin.com/login")
            self.human_delay(3, 5)
        except:
            print("❌ Browser error. Please restart the script.")
            return
        
        try:
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            email_field.send_keys(self.credentials['linkedin']['email'])
            
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.credentials['linkedin']['password'])
            
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            self.human_delay(5, 7)
            
            # Check for verification
            if "checkpoint" in self.driver.current_url or "challenge" in self.driver.current_url:
                print("⚠️  LinkedIn needs verification!")
                print("   Please complete it in the browser window...")
                input("   Press Enter after completing verification: ")
            
            print("✅ Logged into LinkedIn")
        except Exception as e:
            print(f"❌ Login error: {e}")
            return
        
        # Search and apply
        job_titles = ["software engineer", "software developer", "java developer"]
        
        for location in locations:
            for job_title in job_titles[:2]:
                try:
                    search_url = f"https://www.linkedin.com/jobs/search/?f_AL=true&keywords={job_title}&location={location},India"
                    print(f"\n🔍 Searching: {job_title} in {location}")
                    
                    self.driver.get(search_url)
                    self.human_delay(5, 7)
                    
                    # Scroll to load jobs
                    for _ in range(3):
                        self.driver.execute_script("window.scrollBy(0, 800);")
                        self.human_delay(1, 2)
                    
                    # Get job links
                    job_elements = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/jobs/view/']")
                    job_urls = []
                    for elem in job_elements[:max_per_location * 3]:
                        try:
                            url = elem.get_attribute('href')
                            if url and '/jobs/view/' in url:
                                job_urls.append(url)
                        except:
                            continue
                    
                    job_urls = list(set(job_urls))[:max_per_location]
                    print(f"   Found {len(job_urls)} jobs")
                    
                    # Apply to each
                    for job_url in job_urls:
                        try:
                            self.driver.get(job_url)
                            self.human_delay(3, 5)
                            
                            # Get job details
                            try:
                                title = self.driver.find_element(By.CSS_SELECTOR, "h1").text
                            except:
                                title = "Job"
                            
                            try:
                                company = self.driver.find_element(By.CSS_SELECTOR, "a[data-tracking-control-name*='company']").text
                            except:
                                company = "Company"
                            
                            print(f"\n   📝 {title} at {company}")
                            
                            # Click Easy Apply
                            try:
                                easy_apply_btn = WebDriverWait(self.driver, 5).until(
                                    EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Easy Apply')]"))
                                )
                                easy_apply_btn.click()
                                self.human_delay(2, 3)
                                
                                # You can manually complete from here
                                print("      ✓ Easy Apply opened!")
                                print("      ⏸️  Please complete the application manually...")
                                input("      Press Enter after submitting: ")
                                
                                self.applications.append({
                                    'title': title,
                                    'company': company,
                                    'location': location,
                                    'url': job_url,
                                    'source': 'LinkedIn'
                                })
                                print("      ✅ Marked as applied!")
                                
                            except:
                                print("      ⏭️  No Easy Apply button")
                                
                        except Exception as e:
                            print(f"      ❌ Error: {e}")
                            continue
                    
                except Exception as e:
                    print(f"   ❌ Search error: {e}")
                    continue
    
    def apply_indeed(self, locations, max_per_location=3):
        """Apply to Indeed India jobs"""
        print("\n" + "=" * 70)
        print("📍 INDEED INDIA")
        print("=" * 70)
        print("⚠️  DON'T CLOSE THE BROWSER WINDOW!")
        print("=" * 70)
        
        if not self.check_browser_alive():
            return
        
        job_titles = ["software developer", "software engineer", "java developer"]
        
        for location in locations:
            for job_title in job_titles[:2]:
                try:
                    search_url = f"https://in.indeed.com/jobs?q={job_title}&l={location}"
                    print(f"\n🔍 Searching: {job_title} in {location}")
                    print(f"   {search_url}")
                    
                    self.driver.get(search_url)
                    self.human_delay(4, 6)
                    
                    # Scroll to see all jobs
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    self.human_delay(2, 3)
                    
                    # Get job links
                    job_links = []
                    try:
                        job_elements = self.driver.find_elements(By.CSS_SELECTOR, "a[id*='job_'], a.jcs-JobTitle, h2.jobTitle a")
                        
                        for elem in job_elements[:max_per_location * 2]:
                            try:
                                url = elem.get_attribute('href')
                                if url:
                                    job_links.append(url)
                            except:
                                continue
                        
                        job_links = list(set(job_links))[:max_per_location]
                        print(f"   Found {len(job_links)} jobs")
                    except Exception as e:
                        print(f"   ⚠️  Could not find jobs: {e}")
                        continue
                    
                    # Open each job
                    for job_url in job_links:
                        try:
                            self.driver.get(job_url)
                            self.human_delay(3, 5)
                            
                            try:
                                title = self.driver.find_element(By.CSS_SELECTOR, "h1.jobsearch-JobInfoHeader-title, h1").text
                            except:
                                title = "Job"
                            
                            try:
                                company = self.driver.find_element(By.CSS_SELECTOR, "div[data-company-name='true'], span.css-1cxc9zk").text
                            except:
                                company = "Company"
                            
                            print(f"\n   📝 {title} at {company}")
                            print(f"      URL: {job_url}")
                            print("      ⏸️  Manually click 'Apply Now' and complete application...")
                            print("      (Many Indeed jobs redirect to company websites)")
                            
                            response = input("      Did you apply? (y/n): ")
                            if response.lower() == 'y':
                                self.applications.append({
                                    'title': title,
                                    'company': company,
                                    'location': location,
                                    'url': job_url,
                                    'source': 'Indeed India'
                                })
                                print("      ✅ Marked as applied!")
                            else:
                                print("      ⏭️  Skipped")
                            
                        except Exception as e:
                            print(f"      ❌ Error: {e}")
                            continue
                    
                except Exception as e:
                    print(f"   ❌ Search error: {e}")
                    continue
    
    def apply_naukri(self, locations, max_per_location=3):
        """Apply to Naukri.com jobs"""
        print("\n" + "=" * 70)
        print("📍 NAUKRI.COM")
        print("=" * 70)
        print("⚠️  DON'T CLOSE THE BROWSER WINDOW!")
        print("=" * 70)
        
        if not self.check_browser_alive():
            return
        
        # Login to Naukri
        print("🔐 Logging into Naukri...")
        self.driver.get("https://www.naukri.com/nlogin/login")
        self.human_delay(3, 5)
        
        try:
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "usernameInput"))
            )
            email_field.send_keys(self.credentials['naukri']['email'])
            
            password_field = self.driver.find_element(By.ID, "passwordInput")
            password_field.send_keys(self.credentials['naukri']['password'])
            
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            self.human_delay(5, 7)
            print("✅ Logged into Naukri")
        except Exception as e:
            print(f"❌ Login error: {e}")
            print("⚠️  Please login manually...")
            input("Press Enter after logging in: ")
        
        # Search jobs
        job_titles = ["software developer", "software engineer", "java developer"]
        
        for job_title in job_titles[:2]:
            try:
                search_url = f"https://www.naukri.com/{job_title}-jobs-in-india"
                print(f"\n🔍 Searching: {job_title}")
                
                self.driver.get(search_url)
                self.human_delay(5, 7)
                
                # Scroll
                self.driver.execute_script("window.scrollTo(0, 1000);")
                self.human_delay(2, 3)
                
                # Get job cards
                job_links = []
                try:
                    job_elements = self.driver.find_elements(By.CSS_SELECTOR, "a.title, a[href*='/job-listings']")
                    
                    for elem in job_elements[:max_per_location * 2]:
                        try:
                            url = elem.get_attribute('href')
                            if url and 'job-listings' in url:
                                job_links.append(url)
                        except:
                            continue
                    
                    job_links = list(set(job_links))[:max_per_location]
                    print(f"   Found {len(job_links)} jobs")
                except Exception as e:
                    print(f"   ⚠️  Could not find jobs: {e}")
                    continue
                
                # Open each job
                for job_url in job_links:
                    try:
                        self.driver.get(job_url)
                        self.human_delay(3, 5)
                        
                        try:
                            title = self.driver.find_element(By.CSS_SELECTOR, "h1, span.jd-header-title").text
                        except:
                            title = "Job"
                        
                        try:
                            company = self.driver.find_element(By.CSS_SELECTOR, "a.comp-name, div.jd-header-comp-name").text
                        except:
                            company = "Company"
                        
                        print(f"\n   📝 {title} at {company}")
                        
                        # Click Apply button
                        try:
                            apply_button = WebDriverWait(self.driver, 5).until(
                                EC.element_to_be_clickable((By.ID, "apply-button"))
                            )
                            apply_button.click()
                            self.human_delay(2, 3)
                            
                            print("      ✓ Apply button clicked!")
                            print("      ⏸️  Complete the application manually...")
                            input("      Press Enter after submitting: ")
                            
                            self.applications.append({
                                'title': title,
                                'company': company,
                                'location': 'India',
                                'url': job_url,
                                'source': 'Naukri'
                            })
                            print("      ✅ Marked as applied!")
                            
                        except:
                            print("      ⏭️  Apply button not found")
                        
                    except Exception as e:
                        print(f"      ❌ Error: {e}")
                        continue
                
            except Exception as e:
                print(f"   ❌ Search error: {e}")
                continue
    
    def close(self):
        """Close browser"""
        if self.driver:
            self.driver.quit()
            print("\nBrowser closed")


class ApplicationDatabase:
    """Manage job applications database"""
    
    def __init__(self, db_path='all_platforms_applications.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT,
                company TEXT,
                location TEXT,
                job_url TEXT UNIQUE,
                applied_date TEXT,
                source TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_applications(self, applications):
        """Save all applications"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for app in applications:
            try:
                cursor.execute('''
                    INSERT INTO applications 
                    (job_title, company, location, job_url, applied_date, source)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    app['title'],
                    app['company'],
                    app['location'],
                    app['url'],
                    datetime.now().isoformat(),
                    app['source']
                ))
            except:
                continue
        
        conn.commit()
        conn.close()


def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python multi_platform_applier.py <path_to_resume.pdf>")
        return
    
    resume_path = sys.argv[1]
    
    if not os.path.exists(resume_path):
        print(f"❌ Resume file not found: {resume_path}")
        return
    
    # Load config
    try:
        with open('real_config.json', 'r') as f:
            config = json.load(f)
    except:
        print("❌ Config file not found")
        return
    
    print("=" * 70)
    print("🚀 MULTI-PLATFORM JOB APPLICATION SYSTEM")
    print("   LinkedIn + Indeed India + Naukri.com")
    print("=" * 70)
    print("\n⚠️  IMPORTANT RULES:")
    print("   1. Browser will open - DON'T CLOSE IT!")
    print("   2. You complete applications in the browser")
    print("   3. Press Enter in terminal after each application")
    print("   4. System tracks everything automatically")
    print("\n⚠️  IF YOU CLOSE THE BROWSER, THE SCRIPT STOPS!")
    print("=" * 70)
    print("\n⚠️  SEMI-AUTOMATED MODE:")
    print("   - Browser opens jobs for you")
    print("   - You complete applications manually")
    print("   - System tracks what you've applied to")
    print("\n   This avoids bot detection and works 100%!")
    print("=" * 70)
    
    # Parse resume
    print("\n📄 Parsing your resume...")
    parser = ResumeParser(resume_path)
    resume_data = parser.parse()
    
    if not resume_data:
        print("❌ Failed to parse resume")
        return
    
    print(f"✅ Skills: {', '.join(resume_data['skills'][:10])}...")
    
    # Get credentials
    credentials = {
        'linkedin': {
            'email': config['platforms']['linkedin']['email'],
            'password': config['platforms']['linkedin']['password']
        },
        'indeed': {},
        'naukri': {
            'email': config['platforms']['naukri']['email'],
            'password': config['platforms']['naukri']['password']
        }
    }
    
    locations = config['search']['locations']
    
    # Setup
    applier = MultiPlatformApplier(credentials, resume_data, resume_path, config)
    db = ApplicationDatabase()
    
    if not applier.setup_browser():
        return
    
    input("\n✅ Ready to start? Press Enter...")
    
    # Apply to all platforms
    if config['platforms']['linkedin']['enabled']:
        applier.apply_linkedin(locations, max_per_location=3)
    
    if config['platforms']['indeed']['enabled']:
        applier.apply_indeed(locations, max_per_location=2)
    
    if config['platforms']['naukri']['enabled']:
        applier.apply_naukri(locations, max_per_location=2)
    
    # Save and close
    db.save_applications(applier.applications)
    applier.close()
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 SESSION SUMMARY")
    print("=" * 70)
    print(f"Total Applications: {len(applier.applications)}")
    
    by_platform = {}
    for app in applier.applications:
        platform = app['source']
        by_platform[platform] = by_platform.get(platform, 0) + 1
    
    for platform, count in by_platform.items():
        print(f"  {platform}: {count} applications")
    
    print("\nApplications:")
    for i, app in enumerate(applier.applications, 1):
        print(f"  {i}. {app['title']} at {app['company']} ({app['source']})")
    print("=" * 70)


if __name__ == "__main__":
    main()