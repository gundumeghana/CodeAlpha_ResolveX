# ResolveX – Interactive Conflict Management Platform

## Project Overview
ResolveX is a web-based platform designed to help college project teams collaborate efficiently, manage tasks, track contributions, and resolve team conflicts in a structured and transparent manner.
The platform provides a centralized workspace where team members can organize project activities, monitor progress, communicate effectively, and address disagreements before they impact project outcomes.
ResolveX focuses on improving teamwork, accountability, transparency, and productivity in academic and collaborative environments.

## Objective
The main objective of ResolveX is to provide a systematic approach for managing team projects while minimizing conflicts and improving collaboration.
The platform helps teams:
* Assign and track project tasks
* Monitor project progress
* Improve team accountability
* Encourage transparent communication
* Resolve conflicts through structured workflows
* Maintain a complete activity history of project actions

## Goals
* Improve collaboration among project team members
* Ensure fair task distribution and contribution tracking
* Provide a conflict resolution mechanism within teams
* Increase project transparency and accountability
* Help team leaders manage project activities effectively
* Create a professional project management environment for students

## Key Features

### Authentication & Team Management
* User Registration and Login
* Create Team or Join Existing Team
* Team Code-Based Member Invitation
* Team Lead and Member Roles

### Project Management
* Create and Manage Projects
* Track Project Status
* View Project Details
* Monitor Team Progress

### Task Management
* Create and Assign Tasks
* Set Priorities and Deadlines
* Task Workflow Tracking
* Task Progress Monitoring
* Task Comments and Activity Logs

### Conflict Management
* Report Team Conflicts
* Categorize Conflicts
* Add Solutions and Discussions
* Voting-Based Resolution Process
* Conflict History Tracking

### Dashboard & Analytics
* Task Statistics
* Team Statistics
* Conflict Statistics
* Project Progress Monitoring
* Recent Activity Tracking

## Future Enhancements
The following features are planned for future versions of ResolveX:

### Advanced Collaboration
* Real-Time Team Chat
* Team Announcements
* Group Discussion Channels

### Notifications
* Email Notifications
* In-App Alerts
* Deadline Reminders

### Reporting & Analytics
* Detailed Team Performance Reports
* Productivity Analytics
* Project Health Dashboard

### File Management
* Project File Uploads
* Shared Documents
* Resource Repository

### AI-Powered Features
* Conflict Prediction
* Smart Task Assignment
* Automated Project Insights

### Mobile Support
* Responsive Mobile Application
* Android and iOS Support

# Installation & Setup Guide

## Step 1: Extract Project Files
Unzip the project folder into your preferred workspace location.
Example:

```bash
CodeAlpha_ResolveX/
```

---

## Step 2: Open Terminal
Open Command Prompt or VS Code Terminal inside the project folder.

## Step 3: Create Virtual Environment

```bash
python -m venv venv
```

Activate Virtual Environment:

### Windows

```bash
venv\Scripts\activate
```

### Linux/Mac

```bash
source venv/bin/activate
```

---

## Step 4: Install Required Packages

```bash
pip install -r requirements.txt
```

If requirements.txt is unavailable:

```bash
pip install flask flask_sqlalchemy pymysql werkzeug
```

---

## Step 5: Configure MySQL Database

Create a database named:

```sql
CREATE DATABASE resolvex_db;
```

Update database credentials in:

```python
app.config['SQLALCHEMY_DATABASE_URI']
```

Example:

```python
mysql+pymysql://root:@localhost/resolvex_db
```

---

## Step 6: Run Application

```bash
python app.py
```

or

```bash
py app.py
```

---

## Step 7: Access Application

Open your browser and visit:

```text
http://127.0.0.1:5000
```

---

## Sample Login Credentials

### Team Lead

```text
Email: meghana@resolvex.com
Password: meghana
```

### Team Members

```text
Email: nagesh@resolvex.com
Password: nagesh
```

```text
Email: ravi@resolvex.com
Password: ravi
```

```text
Email: priya@resolvex.com
Password: priya
```

```text
Email: anjali@resolvex.com
Password: anjali
```

```text
Email: karthik@resolvex.com
Password: karthik
```

---

## Tech Stack

### Frontend

* HTML5
* CSS3
* JavaScript
* Jinja2 Templates

### Backend

* Python
* Flask

### Database

* MySQL
* SQLAlchemy ORM

### Other Tools

* Font Awesome
* PyMySQL

---

## Conclusion

ResolveX provides a practical solution for managing team projects and resolving conflicts in academic environments. The platform promotes accountability, collaboration, and transparency while helping teams successfully complete projects with minimal communication challenges.
