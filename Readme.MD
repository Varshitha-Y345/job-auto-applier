# 🚀 Automated Job Application System

An intelligent system that automatically applies to relevant job openings based on your resume skills, without requiring manual intervention. After each application, you receive detailed notifications.

## ✨ Features

- **📄 Resume Parsing**: Automatically extracts skills, experience, and contact info from your PDF resume
- **🔍 Job Matching**: Searches multiple job boards (Indeed, LinkedIn) for relevant positions
- **🤖 Auto-Apply**: Automatically submits applications without manual intervention
- **📊 Smart Matching**: Only applies to jobs that match your skills (configurable threshold)
- **📧 Notifications**: Sends email updates after each application session
- **💾 Database Tracking**: Prevents duplicate applications and tracks all submissions
- **🌐 Web Dashboard**: Beautiful interface to view all your applications
- **⏰ Scheduler**: Runs automatically at set intervals (hourly, daily, custom times)

## 📋 Requirements

- Python 3.8 or higher
- PDF resume
- Internet connection

## 🛠️ Installation

### Step 1: Clone or download this project

```bash
# Create a directory for the project
mkdir job-auto-applier
cd job-auto-applier
```

### Step 2: Install Python dependencies

```bash
pip install -r requirements.txt
```

Additional dependency for the scheduler:
```bash
pip install schedule flask
```

### Step 3: Prepare your resume

- Make sure you have your resume in PDF format
- Place it in the project directory or note its path

## 🚀 Usage

### Option 1: Run Once (Manual)

Apply to jobs immediately:

```bash
python job_auto_applier.py path/to/your_resume.pdf
```

Example:
```bash
python job_auto_applier.py my_resume.pdf
```

### Option 2: Run on Schedule (Automatic)

Set up automated running at specific intervals:

```bash
python scheduler.py path/to/your_resume.pdf
```

This will:
- Run immediately on start
- Run every 6 hours (configurable)
- Run at 9 AM, 3 PM, and 9 PM daily (configurable)

### Option 3: View Dashboard

See all your applications in a web interface:

```bash
python dashboard.py
```

Then open your browser to: `http://localhost:5000`

## ⚙️ Configuration

Edit `config.json` to customize:

```json
{
  "email_notifications": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "from_email": "your-email@gmail.com",
    "password": "your-app-password",
    "to_email": "your-email@gmail.com"
  },
  "job_search": {
    "locations": ["Remote", "Bangalore", "Hyderabad"],
    "max_applications_per_day": 10,
    "min_match_score": 2
  },
  "schedule": {
    "run_every_hours": 6,
    "check_times": ["09:00", "15:00", "21:00"]
  }
}
```

### Setting Up Email Notifications

For Gmail:
1. Go to your Google Account settings
2. Enable 2-Factor Authentication
3. Generate an "App Password" for this application
4. Use the app password in `config.json`

## 📊 How It Works

1. **Resume Analysis**: 
   - Extracts all technical skills from your PDF resume
   - Identifies contact information
   - Stores your profile data

2. **Job Search**:
   - Searches Indeed, LinkedIn, and other job boards
   - Filters by location and job type
   - Returns relevant opportunities

3. **Skill Matching**:
   - Compares job requirements with your skills
   - Calculates match score
   - Only applies if match score meets threshold (default: 2+ skills)

4. **Auto-Application**:
   - Fills out application forms automatically
   - Uploads your resume
   - Submits application

5. **Tracking & Notification**:
   - Saves application details to SQLite database
   - Prevents duplicate applications
   - Sends email notification with summary

## 📁 Project Structure

```
job-auto-applier/
├── job_auto_applier.py    # Main application script
├── scheduler.py            # Automated scheduler
├── dashboard.py            # Web dashboard
├── config.json             # Configuration file
├── requirements.txt        # Python dependencies
├── job_applications.db     # SQLite database (created automatically)
└── README.md              # This file
```

## 🔒 Privacy & Security

- All data is stored locally on your machine
- No data is sent to external servers (except job boards)
- Your resume and applications are private
- Database is local SQLite file
- Email credentials stored in local config file

## 🎯 Example Output

```
============================================================
🚀 AUTOMATED JOB APPLICATION SYSTEM
============================================================

📄 Step 1: Parsing your resume...
✅ Found 15 skills:
   Python, JavaScript, React, Node.js, SQL, MongoDB, AWS...

🔍 Step 2: Searching for matching jobs...
✅ Found 8 matching jobs

📝 Step 3: Applying to jobs...
  📝 Applying to: Python Developer at Tech Corp
  ✅ Successfully applied to Python Developer
  📝 Applying to: Full Stack Engineer at StartUp Inc
  ✅ Successfully applied to Full Stack Engineer

📧 Step 4: Sending notifications...
✅ Notification sent for 2 new applications

============================================================
📊 SESSION SUMMARY
============================================================
Jobs Found: 8
New Applications: 2
Already Applied: 0
============================================================
```

## 🔧 Troubleshooting

### Resume not parsing correctly
- Ensure resume is in PDF format
- Check that PDF is not image-based (needs text layer)
- Try simplifying resume formatting

### No jobs found
- Check internet connection
- Verify locations in config.json
- Try adding more skills to your resume

### Email notifications not working
- Verify SMTP settings in config.json
- Check app password for Gmail
- Ensure 2FA is enabled on Gmail account

### Database errors
- Delete `job_applications.db` and restart
- Check file permissions
- Ensure SQLite is installed

## 🚧 Current Limitations (Demo Version)

This is a **proof-of-concept demo**. Production version would need:

1. **Real Job Board Integration**:
   - Indeed API access
   - LinkedIn API credentials
   - Web scraping with Selenium/Playwright

2. **Advanced Form Filling**:
   - Browser automation with Selenium
   - Handling CAPTCHAs
   - Managing multiple job board formats

3. **Enhanced Matching**:
   - NLP for better skill extraction
   - Salary range filtering
   - Company preferences

4. **Production Features**:
   - Error recovery and retry logic
   - Rate limiting to avoid bans
   - Proxy rotation for scraping
   - Cloud deployment option

## 🔮 Future Enhancements

- [ ] Cover letter generation with AI
- [ ] Interview scheduling automation
- [ ] Application status tracking
- [ ] Salary negotiation insights
- [ ] Job board API integrations
- [ ] Mobile app notifications
- [ ] Analytics dashboard
- [ ] Multi-resume support

## 📝 License

This project is for educational purposes. Please respect job board terms of service and use responsibly.

## 🤝 Contributing

Feel free to fork, modify, and improve this system for your needs!

## ⚠️ Disclaimer

**Important**: This is an automated system. Please:
- Review applications before they're sent (use manually first)
- Ensure compliance with job board terms of service
- Use reasonable application limits
- Customize cover letters for each position
- Follow up on applications personally

Automated applications should complement, not replace, personal job search efforts.

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review configuration settings
3. Ensure all dependencies are installed
4. Check log outputs for errors

---

**Good luck with your job search! 🎉**