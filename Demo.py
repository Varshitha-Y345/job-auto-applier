#!/usr/bin/env python3
"""
Demo script to test the job application system without a real PDF
"""

import sys
import os

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(__file__))

# Mock resume data for testing
MOCK_RESUME_DATA = {
    'skills': [
        'Python', 'JavaScript', 'React', 'Node.js', 'Django', 
        'Flask', 'SQL', 'MongoDB', 'PostgreSQL', 'AWS', 
        'Docker', 'Kubernetes', 'Git', 'REST API', 'Machine Learning'
    ],
    'contact_info': {
        'email': 'your.email@example.com',
        'phone': '9876543210'
    },
    'raw_text': 'Mock resume content for testing'
}

def create_mock_resume_parser():
    """Create a mock resume parser for demo"""
    class MockResumeParser:
        def __init__(self, resume_path):
            self.resume_path = resume_path
        
        def parse(self):
            print(f"📄 [DEMO MODE] Using mock resume data")
            return MOCK_RESUME_DATA
    
    return MockResumeParser

def run_demo():
    """Run the demo version"""
    print("=" * 60)
    print("🎮 DEMO MODE - Job Auto Applier")
    print("=" * 60)
    print("\nThis is a demo version that runs without requiring a PDF resume.")
    print("It will use mock data to demonstrate the system.\n")
    
    # Patch the ResumeParser with mock version
    import job_auto_applier
    job_auto_applier.ResumeParser = create_mock_resume_parser()
    
    # Create a dummy resume path
    resume_path = "demo_resume.pdf"
    
    # Run the application
    config = {
        'location': 'India',
        'max_applications_per_day': 10,
        'min_match_score': 2
    }
    
    applier = job_auto_applier.AutoJobApplier(resume_path, config)
    applier.run()
    
    print("\n" + "=" * 60)
    print("✅ Demo completed!")
    print("=" * 60)
    print("\nTo use with your real resume:")
    print("  python3 job_auto_applier.py your_resume.pdf")
    print("\nTo view the dashboard:")
    print("  python3 dashboard.py")
    print("  Then visit: http://localhost:5000")
    print("=" * 60)

if __name__ == "__main__":
    run_demo()