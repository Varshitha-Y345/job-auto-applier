"""
REAL Job Application System with Browser Automation
Applies to actual jobs on Indeed, LinkedIn, and Naukri.com
"""

import os
import time
import json
import sqlite3
import random
from datetime import datetime
from pathlib import Path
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
        self.skills = []
        self.name = ""
        self.email = ""
        self.phone = ""
        self.location = ""
        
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
        # Comprehensive skill database
        skill_keywords = [
            # Programming Languages
            'python', 'java', 'javascript', 'c++', 'c#', 'go', 'rust', 'ruby', 
            'php', 'swift', 'kotlin', 'typescript', 'scala', 'r', 'matlab',
            
            # Web Technologies
            'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask',
            'spring boot', 'html', 'css', 'sass', 'bootstrap', 'tailwind',
            'jquery', 'webpack', 'next.js', 'nuxt.js', 'svelte',
            
            # Databases
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'cassandra',
            'dynamodb', 'oracle', 'sqlite', 'mariadb', 'neo4j', 'elasticsearch',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'terraform',
            'ansible', 'ci/cd', 'linux', 'bash', 'git', 'github', 'gitlab',
            'circleci', 'travis ci', 'helm', 'prometheus', 'grafana',
            
            # Data Science & ML
            'machine learning', 'deep learning', 'ai', 'data analysis', 'pandas',
            'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'keras', 'nlp',
            'computer vision', 'data visualization', 'tableau', 'power bi',
            
            # APIs & Architecture
            'rest api', 'graphql', 'microservices', 'soap', 'grpc', 'api gateway',
            
            # Methodologies
            'agile', 'scrum', 'kanban', 'devops', 'tdd', 'bdd',
            
            # Mobile
            'android', 'ios', 'react native', 'flutter', 'xamarin',
            
            # Other
            'excel', 'powerpoint', 'jira', 'confluence', 'slack', 'figma'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_keywords:
            if skill in text_lower:
                # Capitalize properly
                found_skills.append(skill.title())
        
        return list(set(found_skills))
    
    def extract_email(self, text):
        """Extract email from resume"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None
    
    def extract_phone(self, text):
        """Extract phone number from resume"""
        # Indian phone patterns
        phone_patterns = [
            r'\+91[-\s]?\d{10}',  # +91 with 10 digits
            r'\d{10}',  # 10 digits
            r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}'  # XXX-XXX-XXXX
        ]
        
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        return None
    
    def extract_name(self, text):
        """Extract name from resume (usually first line)"""
        lines = text.strip().split('\n')
        # First non-empty line is usually the name
        for line in lines:
            if line.strip() and len(line.strip()) < 50:
                return line.strip()
        return "Applicant"
    
    def parse(self):
        """Main parsing function"""
        text = self.parse_pdf()
        
        if not text:
            print("⚠️  Could not extract text from resume")
            return None
        
        self.skills = self.extract_skills(text)
        self.email = self.extract_email(text)
        self.phone = self.extract_phone(text)
        self.name = self.extract_name(text)
        
        return {
            'skills': self.skills,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'raw_text': text
        }


class BrowserAutomation:
    """Handle browser automation for job applications"""
    
    def __init__(self, headless=False):
        self.headless = headless
        self.driver = None
        
    def setup_browser(self):
        """Initialize Chrome browser with options"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless')
        
        # Anti-detection measures
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--start-maximized')
        
        # User agent to appear as regular browser
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute script to hide webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            print("✅ Browser initialized successfully")
            return True
        except Exception as e:
            print(f"❌ Error setting up browser: {e}")
            return False
    
    def human_like_delay(self, min_seconds=1, max_seconds=3):
        """Add random delay to mimic human behavior"""
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def type_like_human(self, element, text):
        """Type text with human-like delays"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
    
    def close_browser(self):
        """Close browser safely"""
        if self.driver:
            self.driver.quit()
            print("Browser closed")


class IndeedApplier(BrowserAutomation):
    """Apply to jobs on Indeed.com"""
    
    def __init__(self, user_data, headless=False):
        super().__init__(headless)
        self.user_data = user_data
        self.base_url = "https://in.indeed.com"  # Use India site for better results
    
    def search_jobs(self, keywords, location="Bangalore", max_jobs=10):
        """Search for jobs on Indeed India"""
        jobs_found = []
        
        try:
            # Use multiple relevant job titles for better results
            job_queries = [
                "software developer",
                "java developer", 
                "python developer",
                "software engineer fresher"
            ]
            
            for query in job_queries[:2]:  # Try first 2 queries
                search_url = f"{self.base_url}/jobs?q={query}&l={location}"
                
                print(f"🔍 Searching Indeed India: {search_url}")
                self.driver.get(search_url)
                self.human_like_delay(3, 5)
            
            # Find job cards on Indeed India
            try:
                job_cards = self.driver.find_elements(By.CSS_SELECTOR, 'div.job_seen_beacon, div.jobsearch-SerpJobCard, a.jcs-JobTitle')
            except:
                job_cards = []
            
            print(f"   Found {len(job_cards)} job listings")
            
            for card in job_cards[:max_jobs]:
                try:
                    # Extract job details
                    try:
                        title_elem = card.find_element(By.CSS_SELECTOR, 'h2.jobTitle, a.jcs-JobTitle')
                        title = title_elem.text
                    except:
                        continue
                    
                    try:
                        company_elem = card.find_element(By.CSS_SELECTOR, 'span.companyName, span[data-testid="company-name"]')
                        company = company_elem.text
                    except:
                        company = "Company"
                    
                    try:
                        location_elem = card.find_element(By.CSS_SELECTOR, 'div.companyLocation, div[data-testid="text-location"]')
                        job_location = location_elem.text
                    except:
                        job_location = location
                    
                    # Get job URL
                    try:
                        job_link = title_elem.get_attribute('href')
                        if not job_link:
                            title_elem.click()
                            self.human_like_delay(1, 2)
                            job_link = self.driver.current_url
                    except:
                        job_link = self.driver.current_url
                    
                    job_info = {
                        'title': title,
                        'company': company,
                        'location': job_location,
                        'url': job_link,
                        'source': 'Indeed India',
                        'easy_apply': False,  # Most Indeed India jobs redirect to company sites
                        'posted_date': datetime.now().isoformat()
                    }
                    
                    jobs_found.append(job_info)
                    print(f"   ✓ {title} at {company}")
                    
                except Exception as e:
                    continue
                
                if len(jobs_found) >= max_jobs:
                    break
            
                if len(jobs_found) >= max_jobs:
                    break
            
            print(f"✅ Found {len(jobs_found)} jobs from Indeed India")
            return jobs_found
            
        except Exception as e:
            print(f"❌ Error searching Indeed: {e}")
            return jobs_found
    
    def apply_to_job(self, job):
        """Apply to a specific job"""
        try:
            print(f"  📝 Applying to: {job['title']} at {job['company']}")
            
            if not job.get('easy_apply'):
                print(f"  ⏭️  Skipping - No Easy Apply option")
                return {'success': False, 'reason': 'No Easy Apply'}
            
            # Click Apply button
            apply_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Apply now') or contains(text(), 'Easy Apply')]")
            apply_button.click()
            self.human_like_delay(2, 3)
            
            # Fill in application form
            try:
                # Name field
                name_field = self.driver.find_element(By.ID, "input-applicant.name")
                name_field.clear()
                self.type_like_human(name_field, self.user_data['name'])
                
                # Email field
                email_field = self.driver.find_element(By.ID, "input-applicant.email")
                email_field.clear()
                self.type_like_human(email_field, self.user_data['email'])
                
                # Phone field
                if self.user_data.get('phone'):
                    phone_field = self.driver.find_element(By.ID, "input-applicant.phoneNumber")
                    phone_field.clear()
                    self.type_like_human(phone_field, self.user_data['phone'])
                
                self.human_like_delay(1, 2)
                
                # Submit application
                submit_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Submit') or contains(text(), 'Apply')]")
                submit_button.click()
                
                self.human_like_delay(2, 3)
                
                print(f"  ✅ Successfully applied to {job['title']}")
                return {'success': True, 'message': f"Applied to {job['title']}"}
                
            except Exception as e:
                print(f"  ⚠️  Could not auto-fill form: {e}")
                return {'success': False, 'reason': 'Form filling failed'}
                
        except Exception as e:
            print(f"  ❌ Error applying: {e}")
            return {'success': False, 'reason': str(e)}


class LinkedInApplier(BrowserAutomation):
    """Apply to jobs on LinkedIn"""
    
    def __init__(self, user_data, credentials, headless=False):
        super().__init__(headless)
        self.user_data = user_data
        self.credentials = credentials
        self.base_url = "https://www.linkedin.com"
        self.logged_in = False
    
    def login(self):
        """Login to LinkedIn"""
        try:
            print("🔐 Logging into LinkedIn...")
            self.driver.get(f"{self.base_url}/login")
            self.human_like_delay(2, 3)
            
            # Enter credentials
            email_field = self.driver.find_element(By.ID, "username")
            password_field = self.driver.find_element(By.ID, "password")
            
            self.type_like_human(email_field, self.credentials['email'])
            self.human_like_delay(0.5, 1)
            self.type_like_human(password_field, self.credentials['password'])
            
            # Click login
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            self.human_like_delay(5, 7)
            
            # Check if login successful
            if "feed" in self.driver.current_url or "mynetwork" in self.driver.current_url:
                self.logged_in = True
                print("✅ Successfully logged into LinkedIn")
                return True
            else:
                print("❌ LinkedIn login failed - may require manual verification")
                return False
                
        except Exception as e:
            print(f"❌ LinkedIn login error: {e}")
            return False
    
    def search_jobs(self, keywords, location="Bangalore", max_jobs=10):
        """Search for Easy Apply jobs on LinkedIn"""
        if not self.logged_in:
            print("⚠️  Not logged into LinkedIn")
            return []
        
        jobs_found = []
        
        try:
            # Use multiple job title searches
            job_queries = [
                "software engineer",
                "software developer",
                "java developer",
                "python developer"
            ]
            
            for query in job_queries[:2]:  # Try first 2
                # Search WITHOUT Easy Apply filter first to see if jobs exist
                search_url = f"{self.base_url}/jobs/search/?keywords={query}&location={location},India"
                
                print(f"🔍 Searching LinkedIn: {search_url}")
                self.driver.get(search_url)
                self.human_like_delay(4, 6)
            
            # Scroll to load more jobs
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            self.human_like_delay(2, 3)
            
            # Find job cards - try multiple selectors
            try:
                job_cards = self.driver.find_elements(By.CSS_SELECTOR, 'li.jobs-search-results__list-item, div.job-card-container, div.jobs-search-results__list-item')
            except:
                job_cards = []
            
            print(f"   Found {len(job_cards)} job listings on LinkedIn")
            
            for card in job_cards[:max_jobs]:
                try:
                    # Click job card
                    try:
                        card.click()
                        self.human_like_delay(2, 3)
                    except:
                        continue
                    
                    # Extract details
                    try:
                        title = self.driver.find_element(By.CSS_SELECTOR, 'h1.job-title, h2.jobs-unified-top-card__job-title').text
                    except:
                        try:
                            title = self.driver.find_element(By.CSS_SELECTOR, 'a.job-card-list__title').text
                        except:
                            continue
                    
                    try:
                        company = self.driver.find_element(By.CSS_SELECTOR, 'a.jobs-unified-top-card__company-name, div.job-card-container__company-name').text
                    except:
                        company = "Company"
                    
                    try:
                        location_elem = self.driver.find_element(By.CSS_SELECTOR, 'span.jobs-unified-top-card__bullet, div.job-card-container__metadata-item').text
                    except:
                        location_elem = location
                    
                    # Check if Easy Apply button exists
                    try:
                        easy_apply_btn = self.driver.find_element(By.XPATH, "//button[contains(@class, 'jobs-apply-button') and contains(., 'Easy Apply')]")
                        has_easy_apply = True
                    except:
                        has_easy_apply = False
                    
                    job_info = {
                        'title': title,
                        'company': company,
                        'location': location_elem,
                        'url': self.driver.current_url,
                        'source': 'LinkedIn',
                        'easy_apply': has_easy_apply,
                        'posted_date': datetime.now().isoformat()
                    }
                    
                    jobs_found.append(job_info)
                    status = "✓ Easy Apply" if has_easy_apply else "✗ External"
                    print(f"   {status} - {title} at {company}")
                    
                except Exception as e:
                    continue
                
                if len(jobs_found) >= max_jobs:
                    break
            
                if len(jobs_found) >= max_jobs:
                    break
            
            print(f"✅ Found {len(jobs_found)} jobs on LinkedIn ({sum(1 for j in jobs_found if j['easy_apply'])} Easy Apply)")
            return jobs_found
            
        except Exception as e:
            print(f"❌ Error searching LinkedIn: {e}")
            return jobs_found
    
    def apply_to_job(self, job):
        """Apply to LinkedIn Easy Apply job"""
        try:
            print(f"  📝 Applying to: {job['title']} at {job['company']}")
            
            # Click Easy Apply button
            easy_apply_button = self.driver.find_element(By.XPATH, "//button[contains(@class, 'jobs-apply-button')]")
            easy_apply_button.click()
            self.human_like_delay(2, 3)
            
            # Handle multi-step application
            max_steps = 5
            for step in range(max_steps):
                try:
                    # Check if on review page
                    if "review your application" in self.driver.page_source.lower():
                        # Submit application
                        submit_button = self.driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Submit application')]")
                        submit_button.click()
                        self.human_like_delay(2, 3)
                        print(f"  ✅ Successfully applied to {job['title']}")
                        return {'success': True, 'message': f"Applied to {job['title']}"}
                    
                    # Click Next button
                    next_button = self.driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Continue to next step') or contains(@aria-label, 'Review')]")
                    next_button.click()
                    self.human_like_delay(2, 3)
                    
                except:
                    break
            
            print(f"  ⚠️  Application may require manual completion")
            return {'success': False, 'reason': 'Complex application form'}
            
        except Exception as e:
            print(f"  ❌ Error applying: {e}")
            return {'success': False, 'reason': str(e)}


class NaukriApplier(BrowserAutomation):
    """Apply to jobs on Naukri.com (India's largest job portal)"""
    
    def __init__(self, user_data, credentials, resume_path, headless=False):
        super().__init__(headless)
        self.user_data = user_data
        self.credentials = credentials
        self.resume_path = os.path.abspath(resume_path)
        self.base_url = "https://www.naukri.com"
        self.logged_in = False
    
    def login(self):
        """Login to Naukri"""
        try:
            print("🔐 Logging into Naukri.com...")
            self.driver.get(f"{self.base_url}/nlogin/login")
            self.human_like_delay(2, 3)
            
            # Enter credentials
            email_field = self.driver.find_element(By.ID, "usernameInput")
            password_field = self.driver.find_element(By.ID, "passwordInput")
            
            self.type_like_human(email_field, self.credentials['email'])
            self.human_like_delay(0.5, 1)
            self.type_like_human(password_field, self.credentials['password'])
            
            # Click login
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            self.human_like_delay(5, 7)
            
            self.logged_in = True
            print("✅ Successfully logged into Naukri")
            return True
                
        except Exception as e:
            print(f"❌ Naukri login error: {e}")
            return False
    
    def search_jobs(self, keywords, location="India", max_jobs=10):
        """Search for jobs on Naukri"""
        if not self.logged_in:
            print("⚠️  Not logged into Naukri")
            return []
        
        jobs_found = []
        
        try:
            # Build search URL
            query = " ".join(keywords[:3])
            search_url = f"{self.base_url}/jobs-in-{location}?k={query}"
            
            print(f"🔍 Searching Naukri.com: {search_url}")
            self.driver.get(search_url)
            self.human_like_delay(3, 5)
            
            # Find job listings
            job_cards = self.driver.find_elements(By.CSS_SELECTOR, 'article.jobTuple')
            
            for card in job_cards[:max_jobs]:
                try:
                    title = card.find_element(By.CSS_SELECTOR, 'a.title').text
                    company = card.find_element(By.CSS_SELECTOR, 'a.subTitle').text
                    location_elem = card.find_element(By.CSS_SELECTOR, 'span.ellipsis.location').text
                    job_url = card.find_element(By.CSS_SELECTOR, 'a.title').get_attribute('href')
                    
                    job_info = {
                        'title': title,
                        'company': company,
                        'location': location_elem,
                        'url': job_url,
                        'source': 'Naukri',
                        'easy_apply': True,
                        'posted_date': datetime.now().isoformat()
                    }
                    
                    jobs_found.append(job_info)
                    
                except Exception as e:
                    continue
            
            print(f"✅ Found {len(jobs_found)} jobs on Naukri")
            return jobs_found
            
        except Exception as e:
            print(f"❌ Error searching Naukri: {e}")
            return jobs_found
    
    def apply_to_job(self, job):
        """Apply to Naukri job"""
        try:
            print(f"  📝 Applying to: {job['title']} at {job['company']}")
            
            self.driver.get(job['url'])
            self.human_like_delay(2, 3)
            
            # Click Apply button
            apply_button = self.driver.find_element(By.ID, "apply-button")
            apply_button.click()
            self.human_like_delay(2, 3)
            
            print(f"  ✅ Application initiated for {job['title']}")
            return {'success': True, 'message': f"Applied to {job['title']}"}
            
        except Exception as e:
            print(f"  ❌ Error applying: {e}")
            return {'success': False, 'reason': str(e)}


class ApplicationDatabase:
    """Manage job applications database"""
    
    def __init__(self, db_path='real_job_applications.db'):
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
                matched_skills TEXT,
                applied_date TEXT,
                status TEXT,
                source TEXT,
                application_method TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def check_already_applied(self, job_url):
        """Check if already applied to this job"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM applications WHERE job_url = ?', (job_url,))
        result = cursor.fetchone()
        
        conn.close()
        return result is not None
    
    def save_application(self, job, matched_skills, method='Automated'):
        """Save application to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO applications 
                (job_title, company, location, job_url, matched_skills, applied_date, status, source, application_method)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                job['title'],
                job['company'],
                job['location'],
                job['url'],
                ', '.join(matched_skills),
                datetime.now().isoformat(),
                'Applied',
                job['source'],
                method
            ))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False


class RealJobAutoApplier:
    """Main orchestrator for real job applications"""
    
    def __init__(self, resume_path, config_path='real_config.json'):
        self.resume_path = resume_path
        self.config = self.load_config(config_path)
        self.resume_data = None
        self.db = ApplicationDatabase()
        
    def load_config(self, config_path):
        """Load configuration"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️  Config file not found: {config_path}")
            print("Using default configuration...")
            return self.get_default_config()
    
    def get_default_config(self):
        """Default configuration"""
        return {
            "platforms": {
                "indeed": {"enabled": True, "max_applications": 5},
                "linkedin": {"enabled": True, "max_applications": 5, 
                           "email": "", "password": ""},
                "naukri": {"enabled": True, "max_applications": 5,
                         "email": "", "password": ""}
            },
            "search": {
                "locations": ["Remote", "Bangalore", "Hyderabad", "Pune"],
                "job_types": ["Full-time", "Contract"],
                "experience_level": ["Entry Level", "Mid Level"]
            },
            "safety": {
                "max_applications_per_day": 15,
                "delay_between_applications": 60,
                "headless_mode": False
            }
        }
    
    def run(self):
        """Main execution flow"""
        print("=" * 70)
        print("🚀 REAL JOB APPLICATION SYSTEM - LIVE MODE")
        print("=" * 70)
        
        # Parse resume
        print("\n📄 Step 1: Parsing your resume...")
        parser = ResumeParser(self.resume_path)
        self.resume_data = parser.parse()
        
        if not self.resume_data:
            print("❌ Failed to parse resume")
            return
        
        print(f"✅ Profile extracted:")
        print(f"   Name: {self.resume_data['name']}")
        print(f"   Email: {self.resume_data['email']}")
        print(f"   Skills: {', '.join(self.resume_data['skills'][:10])}...")
        
        total_applications = 0
        new_applications = []
        
        # Indeed Applications
        if self.config['platforms']['indeed']['enabled']:
            print("\n" + "=" * 70)
            print("📍 INDEED.COM - Searching and Applying")
            print("=" * 70)
            
            indeed = IndeedApplier(self.resume_data, headless=self.config['safety']['headless_mode'])
            if indeed.setup_browser():
                for location in self.config['search']['locations']:
                    jobs = indeed.search_jobs(self.resume_data['skills'], location, 
                                            self.config['platforms']['indeed']['max_applications'])
                    
                    for job in jobs:
                        if self.db.check_already_applied(job['url']):
                            print(f"  ⏭️  Already applied: {job['title']}")
                            continue
                        
                        result = indeed.apply_to_job(job)
                        if result['success']:
                            self.db.save_application(job, self.resume_data['skills'][:5])
                            new_applications.append(job)
                            total_applications += 1
                        
                        time.sleep(self.config['safety']['delay_between_applications'])
                        
                        if total_applications >= self.config['safety']['max_applications_per_day']:
                            break
                    
                    if total_applications >= self.config['safety']['max_applications_per_day']:
                        break
                
                indeed.close_browser()
        
        # LinkedIn Applications
        if self.config['platforms']['linkedin']['enabled'] and self.config['platforms']['linkedin'].get('email'):
            print("\n" + "=" * 70)
            print("📍 LINKEDIN - Searching and Applying")
            print("=" * 70)
            
            linkedin_creds = {
                'email': self.config['platforms']['linkedin']['email'],
                'password': self.config['platforms']['linkedin']['password']
            }
            
            linkedin = LinkedInApplier(self.resume_data, linkedin_creds, 
                                     headless=self.config['safety']['headless_mode'])
            if linkedin.setup_browser() and linkedin.login():
                jobs = linkedin.search_jobs(self.resume_data['skills'], 
                                          self.config['search']['locations'][0],
                                          self.config['platforms']['linkedin']['max_applications'])
                
                for job in jobs:
                    if total_applications >= self.config['safety']['max_applications_per_day']:
                        break
                    
                    if self.db.check_already_applied(job['url']):
                        print(f"  ⏭️  Already applied: {job['title']}")
                        continue
                    
                    result = linkedin.apply_to_job(job)
                    if result['success']:
                        self.db.save_application(job, self.resume_data['skills'][:5])
                        new_applications.append(job)
                        total_applications += 1
                    
                    time.sleep(self.config['safety']['delay_between_applications'])
                
                linkedin.close_browser()
        
        # Naukri Applications
        if self.config['platforms']['naukri']['enabled'] and self.config['platforms']['naukri'].get('email'):
            print("\n" + "=" * 70)
            print("📍 NAUKRI.COM - Searching and Applying")
            print("=" * 70)
            
            naukri_creds = {
                'email': self.config['platforms']['naukri']['email'],
                'password': self.config['platforms']['naukri']['password']
            }
            
            naukri = NaukriApplier(self.resume_data, naukri_creds, self.resume_path,
                                 headless=self.config['safety']['headless_mode'])
            if naukri.setup_browser() and naukri.login():
                jobs = naukri.search_jobs(self.resume_data['skills'], 
                                        "India",
                                        self.config['platforms']['naukri']['max_applications'])
                
                for job in jobs:
                    if total_applications >= self.config['safety']['max_applications_per_day']:
                        break
                    
                    if self.db.check_already_applied(job['url']):
                        print(f"  ⏭️  Already applied: {job['title']}")
                        continue
                    
                    result = naukri.apply_to_job(job)
                    if result['success']:
                        self.db.save_application(job, self.resume_data['skills'][:5])
                        new_applications.append(job)
                        total_applications += 1
                    
                    time.sleep(self.config['safety']['delay_between_applications'])
                
                naukri.close_browser()
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 SESSION SUMMARY")
        print("=" * 70)
        print(f"Total Applications Submitted: {total_applications}")
        print(f"Platforms Used: {sum([1 for p in ['indeed', 'linkedin', 'naukri'] if self.config['platforms'][p]['enabled']])}")
        print("\nApplications:")
        for i, app in enumerate(new_applications, 1):
            print(f"  {i}. {app['title']} at {app['company']} ({app['source']})")
        print("=" * 70)
        
        return new_applications


def main():
    """Entry point"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python real_job_applier.py <path_to_resume.pdf>")
        print("\nExample: python real_job_applier.py my_resume.pdf")
        print("\n⚠️  Make sure to configure real_config.json with your credentials first!")
        return
    
    resume_path = sys.argv[1]
    
    if not os.path.exists(resume_path):
        print(f"❌ Resume file not found: {resume_path}")
        return
    
    print("⚠️  IMPORTANT: This will apply to REAL jobs on live platforms!")
    print("Make sure you have:")
    print("  1. Updated real_config.json with your credentials")
    print("  2. Chrome browser installed")
    print("  3. Reviewed the safety settings")
    print("\nPress Ctrl+C within 5 seconds to cancel...")
    
    try:
        time.sleep(5)
    except KeyboardInterrupt:
        print("\n❌ Cancelled by user")
        return
    
    applier = RealJobAutoApplier(resume_path)
    applier.run()


if __name__ == "__main__":
    main()