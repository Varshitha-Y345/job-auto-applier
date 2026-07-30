"""
Automated Job Application System
Scans resume, monitors job boards, auto-applies, and sends notifications
"""

import os
import json
import time
import re
from datetime import datetime
from pathlib import Path
import PyPDF2
import requests
from bs4 import BeautifulSoup
import sqlite3
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib


class ResumeParser:
    """Extract skills and information from resume"""
    
    def __init__(self, resume_path):
        self.resume_path = resume_path
        self.skills = []
        self.experience = []
        self.education = []
        self.contact_info = {}
        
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
        # Common technical skills database
        skill_keywords = [
            'python', 'java', 'javascript', 'react', 'node.js', 'angular', 'vue',
            'sql', 'mongodb', 'postgresql', 'mysql', 'docker', 'kubernetes',
            'aws', 'azure', 'gcp', 'git', 'ci/cd', 'jenkins', 'terraform',
            'machine learning', 'deep learning', 'ai', 'data analysis',
            'django', 'flask', 'spring boot', 'rest api', 'graphql',
            'html', 'css', 'typescript', 'c++', 'c#', 'go', 'rust',
            'agile', 'scrum', 'devops', 'linux', 'bash', 'powershell'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_keywords:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        return list(set(found_skills))
    
    def extract_email(self, text):
        """Extract email from resume"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None
    
    def extract_phone(self, text):
        """Extract phone number from resume"""
        phone_pattern = r'\b\d{10}\b|\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b'
        matches = re.findall(phone_pattern, text)
        return matches[0] if matches else None
    
    def parse(self):
        """Main parsing function"""
        text = self.parse_pdf()
        
        if not text:
            print("⚠️  Could not extract text from resume")
            return None
        
        self.skills = self.extract_skills(text)
        self.contact_info['email'] = self.extract_email(text)
        self.contact_info['phone'] = self.extract_phone(text)
        
        return {
            'skills': self.skills,
            'contact_info': self.contact_info,
            'raw_text': text
        }


class JobScraper:
    """Scrape job listings from various platforms"""
    
    def __init__(self, skills):
        self.skills = skills
        self.jobs = []
    
    def search_indeed(self, location="Remote", max_results=10):
        """Search Indeed for jobs (simplified demo version)"""
        # Note: This is a simplified demo. Real implementation needs Indeed API or advanced scraping
        print(f"🔍 Searching Indeed for jobs matching: {', '.join(self.skills[:5])}...")
        
        # Demo jobs for testing
        demo_jobs = [
            {
                'title': 'Python Developer',
                'company': 'Tech Corp',
                'location': 'Remote',
                'url': 'https://example.com/job1',
                'description': 'Looking for Python developer with Django, REST API experience',
                'posted_date': datetime.now().isoformat(),
                'source': 'Indeed'
            },
            {
                'title': 'Full Stack Engineer',
                'company': 'StartUp Inc',
                'location': 'Bangalore',
                'url': 'https://example.com/job2',
                'description': 'React, Node.js, MongoDB, AWS required',
                'posted_date': datetime.now().isoformat(),
                'source': 'Indeed'
            },
            {
                'title': 'Data Analyst',
                'company': 'DataCo',
                'location': 'Hyderabad',
                'url': 'https://example.com/job3',
                'description': 'Python, SQL, Machine Learning, Data Analysis',
                'posted_date': datetime.now().isoformat(),
                'source': 'Indeed'
            }
        ]
        
        return demo_jobs
    
    def search_linkedin(self, location="India", max_results=10):
        """Search LinkedIn for jobs (simplified demo version)"""
        print(f"🔍 Searching LinkedIn for jobs matching: {', '.join(self.skills[:5])}...")
        
        # Demo jobs
        demo_jobs = [
            {
                'title': 'Backend Developer',
                'company': 'LinkedIn Corp',
                'location': 'Remote',
                'url': 'https://linkedin.com/job1',
                'description': 'Java, Spring Boot, Microservices, AWS',
                'posted_date': datetime.now().isoformat(),
                'source': 'LinkedIn'
            },
            {
                'title': 'DevOps Engineer',
                'company': 'Cloud Systems',
                'location': 'Pune',
                'url': 'https://linkedin.com/job2',
                'description': 'Docker, Kubernetes, CI/CD, Terraform',
                'posted_date': datetime.now().isoformat(),
                'source': 'LinkedIn'
            }
        ]
        
        return demo_jobs
    
    def match_jobs(self, jobs):
        """Match jobs against user skills"""
        matched_jobs = []
        
        for job in jobs:
            description_lower = job['description'].lower()
            matched_skills = []
            
            for skill in self.skills:
                if skill.lower() in description_lower:
                    matched_skills.append(skill)
            
            if len(matched_skills) >= 2:  # At least 2 skills match
                job['matched_skills'] = matched_skills
                job['match_score'] = len(matched_skills)
                matched_jobs.append(job)
        
        # Sort by match score
        matched_jobs.sort(key=lambda x: x['match_score'], reverse=True)
        return matched_jobs


class ApplicationManager:
    """Manage job applications and database"""
    
    def __init__(self, db_path='job_applications.db'):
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
                match_score INTEGER,
                applied_date TEXT,
                status TEXT,
                source TEXT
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
    
    def save_application(self, job):
        """Save application to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO applications 
                (job_title, company, location, job_url, matched_skills, match_score, applied_date, status, source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                job['title'],
                job['company'],
                job['location'],
                job['url'],
                ', '.join(job['matched_skills']),
                job['match_score'],
                datetime.now().isoformat(),
                'Applied',
                job['source']
            ))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False
    
    def get_applications(self, limit=50):
        """Get recent applications"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT job_title, company, location, matched_skills, applied_date, status, source
            FROM applications
            ORDER BY applied_date DESC
            LIMIT ?
        ''', (limit,))
        
        results = cursor.fetchall()
        conn.close()
        
        return results


class JobApplier:
    """Handle automatic job applications"""
    
    def __init__(self, user_info):
        self.user_info = user_info
    
    def apply_to_job(self, job):
        """
        Auto-apply to a job (simplified demo)
        In production, this would use Selenium/Playwright to fill forms
        """
        print(f"  📝 Applying to: {job['title']} at {job['company']}")
        
        # Simulate application process
        time.sleep(1)  # Simulate form filling
        
        # In real implementation, this would:
        # 1. Open job URL with Selenium
        # 2. Click "Apply" button
        # 3. Fill in contact info
        # 4. Upload resume
        # 5. Answer screening questions (if any)
        # 6. Submit application
        
        return {
            'success': True,
            'message': f"Successfully applied to {job['title']}"
        }


class NotificationService:
    """Send email notifications about applications"""
    
    def __init__(self, smtp_config=None):
        self.smtp_config = smtp_config or {}
    
    def send_email(self, to_email, subject, body):
        """Send email notification"""
        # For demo purposes, just print to console
        # In production, configure with your email provider
        
        print(f"\n📧 EMAIL NOTIFICATION:")
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        print(f"Body:\n{body}")
        print("-" * 60)
        
        # Uncomment and configure for real email sending:
        """
        try:
            msg = MIMEMultipart()
            msg['From'] = self.smtp_config.get('from_email')
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_config.get('smtp_server'), 
                                 self.smtp_config.get('smtp_port', 587))
            server.starttls()
            server.login(self.smtp_config.get('username'), 
                        self.smtp_config.get('password'))
            server.send_message(msg)
            server.quit()
            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
        """
    
    def notify_applications(self, applications):
        """Send notification about new applications"""
        if not applications:
            return
        
        subject = f"✅ {len(applications)} New Job Applications Submitted"
        
        body = "Your automated job application system has submitted the following applications:\n\n"
        
        for i, app in enumerate(applications, 1):
            body += f"{i}. {app['title']} at {app['company']}\n"
            body += f"   Location: {app['location']}\n"
            body += f"   Matched Skills: {', '.join(app['matched_skills'])}\n"
            body += f"   Match Score: {app['match_score']}/10\n"
            body += f"   Source: {app['source']}\n"
            body += f"   URL: {app['url']}\n\n"
        
        body += f"\nTotal applications today: {len(applications)}"
        body += "\n\nGood luck with your job search! 🚀"
        
        # For demo, print to console
        self.send_email("your-email@example.com", subject, body)


class AutoJobApplier:
    """Main orchestrator class"""
    
    def __init__(self, resume_path, config=None):
        self.resume_path = resume_path
        self.config = config or {}
        self.resume_data = None
        self.db_manager = ApplicationManager()
        self.notification_service = NotificationService()
    
    def run(self):
        """Main execution flow"""
        print("=" * 60)
        print("🚀 AUTOMATED JOB APPLICATION SYSTEM")
        print("=" * 60)
        
        # Step 1: Parse Resume
        print("\n📄 Step 1: Parsing your resume...")
        parser = ResumeParser(self.resume_path)
        self.resume_data = parser.parse()
        
        if not self.resume_data:
            print("❌ Failed to parse resume. Please check the file.")
            return
        
        print(f"✅ Found {len(self.resume_data['skills'])} skills:")
        print(f"   {', '.join(self.resume_data['skills'][:10])}...")
        
        # Step 2: Search for jobs
        print("\n🔍 Step 2: Searching for matching jobs...")
        scraper = JobScraper(self.resume_data['skills'])
        
        all_jobs = []
        all_jobs.extend(scraper.search_indeed())
        all_jobs.extend(scraper.search_linkedin())
        
        matched_jobs = scraper.match_jobs(all_jobs)
        print(f"✅ Found {len(matched_jobs)} matching jobs")
        
        # Step 3: Apply to jobs
        print("\n📝 Step 3: Applying to jobs...")
        applier = JobApplier(self.resume_data)
        new_applications = []
        
        for job in matched_jobs:
            # Check if already applied
            if self.db_manager.check_already_applied(job['url']):
                print(f"  ⏭️  Already applied to: {job['title']} at {job['company']}")
                continue
            
            # Apply to job
            result = applier.apply_to_job(job)
            
            if result['success']:
                # Save to database
                self.db_manager.save_application(job)
                new_applications.append(job)
                print(f"  ✅ {result['message']}")
        
        # Step 4: Send notifications
        print("\n📧 Step 4: Sending notifications...")
        if new_applications:
            self.notification_service.notify_applications(new_applications)
            print(f"✅ Notification sent for {len(new_applications)} new applications")
        else:
            print("ℹ️  No new applications to report")
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 SESSION SUMMARY")
        print("=" * 60)
        print(f"Jobs Found: {len(matched_jobs)}")
        print(f"New Applications: {len(new_applications)}")
        print(f"Already Applied: {len(matched_jobs) - len(new_applications)}")
        print("=" * 60)
        
        return new_applications


def main():
    """Main entry point"""
    import sys
    
    # Check if resume path provided
    if len(sys.argv) < 2:
        print("Usage: python job_auto_applier.py <path_to_resume.pdf>")
        print("\nExample: python job_auto_applier.py my_resume.pdf")
        return
    
    resume_path = sys.argv[1]
    
    # Check if file exists
    if not os.path.exists(resume_path):
        print(f"❌ Error: Resume file not found: {resume_path}")
        return
    
    # Configuration (optional)
    config = {
        'location': 'India',
        'max_applications_per_day': 10,
        'min_match_score': 2
    }
    
    # Run the system
    applier = AutoJobApplier(resume_path, config)
    applier.run()


if __name__ == "__main__":
    main()