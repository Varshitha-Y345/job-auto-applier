"""
Manual Job Finder & Tracker
Opens job pages for you, you apply manually
Tracks everything in database
"""

import os
import json
import sqlite3
from datetime import datetime
import webbrowser
import time


class JobFinder:
    """Find jobs and open them in browser"""
    
    def __init__(self, config):
        self.config = config
        self.db = ApplicationDatabase()
    
    def generate_search_urls(self):
        """Generate search URLs for all platforms"""
        urls = {}
        
        # LinkedIn URLs
        urls['LinkedIn'] = []
        for location in self.config['search']['locations']:
            for job_title in ["software engineer", "software developer", "java developer"]:
                url = f"https://www.linkedin.com/jobs/search/?f_AL=true&keywords={job_title}&location={location},India"
                urls['LinkedIn'].append({
                    'title': f"{job_title.title()} in {location}",
                    'url': url
                })
        
        # Indeed India URLs
        urls['Indeed'] = []
        for location in self.config['search']['locations']:
            for job_title in ["software developer", "software engineer", "java developer"]:
                url = f"https://in.indeed.com/jobs?q={job_title}&l={location}"
                urls['Indeed'].append({
                    'title': f"{job_title.title()} in {location}",
                    'url': url
                })
        
        # Naukri URLs
        urls['Naukri'] = []
        for job_title in ["software-developer", "software-engineer", "java-developer"]:
            url = f"https://www.naukri.com/{job_title}-jobs-in-india"
            urls['Naukri'].append({
                'title': f"{job_title.replace('-', ' ').title()}",
                'url': url
            })
        
        return urls
    
    def run_interactive(self):
        """Interactive mode - open jobs one by one"""
        print("=" * 70)
        print("🎯 MANUAL JOB FINDER & TRACKER")
        print("=" * 70)
        print("\nHow it works:")
        print("1. System opens job search pages in your browser")
        print("2. You browse jobs and apply manually")
        print("3. System tracks which jobs you applied to")
        print("=" * 70)
        
        urls = self.generate_search_urls()
        
        print("\n📋 Available Platforms:")
        print("1. LinkedIn Easy Apply")
        print("2. Indeed India")
        print("3. Naukri.com")
        print("4. All Platforms")
        
        choice = input("\nWhich platform? (1/2/3/4): ")
        
        if choice == '1':
            platforms = ['LinkedIn']
        elif choice == '2':
            platforms = ['Indeed']
        elif choice == '3':
            platforms = ['Naukri']
        else:
            platforms = ['LinkedIn', 'Indeed', 'Naukri']
        
        total_applied = 0
        
        for platform in platforms:
            print(f"\n{'=' * 70}")
            print(f"📍 {platform.upper()}")
            print(f"{'=' * 70}")
            
            for search in urls[platform]:
                print(f"\n🔍 {search['title']}")
                print(f"   Opening: {search['url']}")
                
                # Open in browser
                webbrowser.open(search['url'])
                time.sleep(2)
                
                print("\n   ✓ Browser opened!")
                print("   Browse jobs and apply to ones you like")
                
                while True:
                    response = input("\n   Applied to a job? (y/n/skip): ").lower()
                    
                    if response == 'skip':
                        break
                    elif response == 'n':
                        break
                    elif response == 'y':
                        # Get job details
                        job_title = input("   Job title: ")
                        company = input("   Company: ")
                        job_url = input("   Job URL (paste from browser): ")
                        
                        # Save to database
                        self.db.save_application({
                            'title': job_title,
                            'company': company,
                            'location': search['title'].split(' in ')[-1] if ' in ' in search['title'] else 'India',
                            'url': job_url,
                            'source': platform
                        })
                        
                        total_applied += 1
                        print(f"   ✅ Saved! Total applications: {total_applied}")
                        
                        more = input("   Applied to another? (y/n): ").lower()
                        if more != 'y':
                            break
                
                cont = input("\n   Continue to next search? (y/n): ").lower()
                if cont != 'y':
                    break
        
        print("\n" + "=" * 70)
        print(f"📊 SESSION SUMMARY")
        print("=" * 70)
        print(f"Total Applications Tracked: {total_applied}")
        print(f"Saved to database: all_platforms_applications.db")
        print("=" * 70)


class AutoOpener:
    """Automatically open multiple job search pages"""
    
    def __init__(self, config):
        self.config = config
    
    def open_all_searches(self):
        """Open all job search pages at once"""
        print("=" * 70)
        print("🚀 BATCH JOB SEARCH OPENER")
        print("=" * 70)
        print("\nOpening all job search pages in your browser...")
        print("Apply to jobs manually, then use 'Track Applications' to save them")
        print("=" * 70)
        
        count = 0
        
        # LinkedIn
        print("\n📍 Opening LinkedIn searches...")
        for location in self.config['search']['locations']:
            url = f"https://www.linkedin.com/jobs/search/?f_AL=true&keywords=software engineer&location={location},India"
            webbrowser.open(url)
            count += 1
            time.sleep(1)
        
        # Indeed
        print("📍 Opening Indeed searches...")
        for location in self.config['search']['locations']:
            url = f"https://in.indeed.com/jobs?q=software+developer&l={location}"
            webbrowser.open(url)
            count += 1
            time.sleep(1)
        
        # Naukri
        print("📍 Opening Naukri searches...")
        url = "https://www.naukri.com/software-developer-jobs-in-india"
        webbrowser.open(url)
        count += 1
        
        print(f"\n✅ Opened {count} job search pages in your browser!")
        print("\nNow apply to jobs manually.")
        print("Run this script again and choose 'Track Applications' to save them.")


class ApplicationTracker:
    """Track applications you've already done"""
    
    def __init__(self):
        self.db = ApplicationDatabase()
    
    def track_manually(self):
        """Manually enter applications to track"""
        print("=" * 70)
        print("📝 TRACK YOUR APPLICATIONS")
        print("=" * 70)
        print("\nEnter jobs you've applied to (to track in database)")
        print("=" * 70)
        
        applications = []
        
        while True:
            print("\n" + "-" * 70)
            job_title = input("Job title (or 'done' to finish): ")
            
            if job_title.lower() == 'done':
                break
            
            company = input("Company: ")
            location = input("Location: ")
            job_url = input("Job URL: ")
            source = input("Platform (LinkedIn/Indeed/Naukri): ")
            
            app = {
                'title': job_title,
                'company': company,
                'location': location,
                'url': job_url,
                'source': source
            }
            
            self.db.save_application(app)
            applications.append(app)
            
            print(f"✅ Saved! Total: {len(applications)}")
        
        print("\n" + "=" * 70)
        print(f"📊 SUMMARY")
        print("=" * 70)
        print(f"Total Applications Tracked: {len(applications)}")
        for i, app in enumerate(applications, 1):
            print(f"{i}. {app['title']} at {app['company']} ({app['source']})")
        print("=" * 70)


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
    
    def save_application(self, app):
        """Save application to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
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
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False
    
    def get_all_applications(self):
        """Get all applications"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM applications ORDER BY applied_date DESC')
        results = cursor.fetchall()
        
        conn.close()
        return results


def main():
    """Main menu"""
    
    # Load config
    try:
        with open('real_config.json', 'r') as f:
            config = json.load(f)
    except:
        config = {
            'search': {
                'locations': ['Bangalore', 'Mysore', 'Hyderabad', 'Chennai']
            }
        }
    
    print("\n" + "=" * 70)
    print("🎯 JOB APPLICATION HELPER")
    print("=" * 70)
    print("\nChoose an option:")
    print("1. Interactive Mode (opens jobs one-by-one, you apply)")
    print("2. Batch Open (opens all searches at once)")
    print("3. Track Applications (manually enter jobs you applied to)")
    print("4. View All Applications")
    print("5. Exit")
    print("=" * 70)
    
    choice = input("\nYour choice (1/2/3/4/5): ")
    
    if choice == '1':
        finder = JobFinder(config)
        finder.run_interactive()
    
    elif choice == '2':
        opener = AutoOpener(config)
        opener.open_all_searches()
    
    elif choice == '3':
        tracker = ApplicationTracker()
        tracker.track_manually()
    
    elif choice == '4':
        db = ApplicationDatabase()
        apps = db.get_all_applications()
        
        print("\n" + "=" * 70)
        print(f"📊 ALL APPLICATIONS ({len(apps)} total)")
        print("=" * 70)
        
        for app in apps:
            print(f"\n{app[1]} at {app[2]}")
            print(f"  Location: {app[3]}")
            print(f"  Applied: {app[5][:10]}")
            print(f"  Platform: {app[6]}")
            print(f"  URL: {app[4]}")
    
    elif choice == '5':
        print("\nGoodbye! 👋")


if __name__ == "__main__":
    main()