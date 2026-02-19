```markdown
# taskswiftly

*A Flask-powered to-do list to Google Calendar scheduler*

---

## 📌 Overview

taskswiftly is a full-stack Flask web application that enables authenticated users to create structured to-do tasks and automatically schedule them into Google Calendar.

The system minimizes manual calendar entry by generating time-blocked events based on task duration and repetition count. It supports secure authentication, persistent task storage, scheduling rollback, and completion tracking.

---

## 🚀 Core Features

- User registration and login with validation and CSRF protection  
- Secure password hashing using bcrypt  
- Google Calendar integration with writable calendar selection  
- Dynamic task input (multiple tasks per scheduling session)  
- Configurable task duration and repetition count  
- Automatic sequential event creation  
- Undo scheduling (rollback last scheduling batch)  
- Task completion tracking and archive view  
- Flash messaging for system feedback  

---

## 🏗️ Architecture

- **Backend Framework:** Flask  
- **Database ORM:** SQLAlchemy  
- **Authentication:** Flask-Login  
- **Password Hashing:** Flask-Bcrypt  
- **Google Calendar Integration:** Google Calendar API (`googleapiclient`)  
- **Configuration:** Environment-based (`APP_SETTINGS`)  

---

## 🔐 Authentication & Security

- Secure user registration with uniqueness validation  
- Passwords hashed before database storage  
- Session-based authentication via Flask-Login  
- Protected routes using `@login_required`  
- Flash messaging for login/logout and status updates  

---

## 📅 Google Calendar Integration

- Fetches user calendar list dynamically  
- Filters:
  - Primary calendar  
  - Writable calendars  
  - Read-only calendars (disabled in UI)  
- Creates events based on:
  - Selected date  
  - Starting time  
  - Task duration  
  - Task repetition count  
- Stores generated `event_id` values for rollback support  
- Prevents scheduling into read-only calendars  

---

## 📝 Scheduling Logic

- Stores scheduling metadata (`Form_general`):
  - Calendar name  
  - Date  
  - Starting time  
  - Associated user  

- Stores raw task inputs (`Form_tasks`):
  - Task content  
  - Duration (minutes)  
  - Repetition count  

- Validates:
  - Date presence  
  - Starting time presence  
  - At least one task with valid duration  

- Defaults:
  - Minimum duration: 15 minutes  
  - Minimum repetition count: 1  

- Automatically creates multiple events per task if repetition count > 1  
- Saves scheduled events in `Todo` table for tracking and rollback  

---

## ↩️ Undo Scheduling

The `/unscheduletasks` route:

- Identifies the most recently scheduled batch  
- Deletes corresponding Google Calendar events  
- Updates database records to mark tasks as unscheduled  

This ensures safe rollback of the last scheduling operation.

---

## ✅ Task Management

- `/tasks` — View active scheduled tasks  
- `/completetask/<id>` — Mark task as completed  
- `/archive` — View completed tasks  
- Completion state persists in the database  

---

## 🖥️ Frontend Architecture

- Modular Jinja2 template inheritance (`base.html`)  
- Reusable navigation component (`_navigation.html`)  
- Dedicated pages:
  - `welcome.html` — Landing and overview  
  - `index.html` — Main scheduling interface  
  - `tasks.html` — Active task list  
  - `login.html` — Authentication  
  - `register.html` — User registration  

- Custom CSS styling  
- JavaScript enhancements for:
  - “Today” date shortcut  
  - “Now” time shortcut  

---

## 🗄️ Database Models

taskswiftly uses SQLAlchemy ORM to manage persistent storage of users, scheduling sessions, and tasks.

### 👤 User

- `id` — Primary key  
- `name` — Unique username  
- `email` — User email  
- `password` — Hashed password  

Handles authentication and session identity.

---

### 📝 Form_general

Represents one scheduling session.

- `id`  
- `calendar_name`  
- `date`  
- `starting_time`  
- `user_id`  

Groups multiple tasks under a single scheduling action.

---

### 📋 Form_tasks

Stores raw task inputs.

- `id`  
- `general_id`  
- `content`  
- `time_length`  
- `count_of_tasks`  

Captures original form input before event creation.

---

### ✅ Todo

Represents scheduled calendar events.

- `id`  
- `event_id`  
- `general_id`  
- `content`  
- `scheduled` (1 = scheduled, 0 = unscheduled)  
- `calendar_name`  
- `completed` (1 = completed, 0 = pending)  
- `time_length`  

Tracks scheduled tasks and maintains synchronization with Google Calendar.

---

## 🔄 Data Flow

```

User
↓
Form_general (Scheduling Session)
↓
Form_tasks (Raw Inputs)
↓
Todo (Scheduled Calendar Events)

```

This separation ensures:

- Clear distinction between input data and generated events  
- Batch-level undo capability  
- Persistent task tracking  

---

## 📂 Project Structure

```

templates/    → Jinja2 HTML templates
static/       → CSS, JavaScript, images
models.py     → Database schema
app.py        → Application routes and logic

```

---

## 📂 Key Routes

| Route              | Description                          |
|--------------------|--------------------------------------|
| `/`                | Main scheduling interface            |
| `/unscheduletasks` | Undo last scheduling batch           |
| `/tasks`           | View active scheduled tasks          |
| `/archive`         | View completed tasks                 |
| `/login`           | User login                           |
| `/logout`          | User logout                          |
| `/register`        | User registration                    |
| `/welcome`         | Landing page                         |

---

## ⚙️ Environment Configuration

Application configuration is loaded from:

```

APP_SETTINGS

````

Includes:

- Database URI  
- Secret key  
- Google API credentials  
- Debug settings  

---

## 🔄 Application Flow

1. User registers or logs in  
2. Selects a writable Google Calendar  
3. Enters:
   - Date  
   - Starting time  
   - Task name(s)  
   - Duration  
   - Repetition count  
4. Application:
   - Validates input  
   - Creates Google Calendar events  
   - Stores metadata in database  
5. User can:
   - Mark tasks as completed  
   - View archive  
   - Undo the most recent scheduling batch  

---

## 🚀 Running the Application

```bash
export APP_SETTINGS="your_config_object"
flask run
````

Or:

```bash
python app.py
```

---

## 📖 Summary

taskswiftly bridges task management and calendar scheduling by combining structured task input, automated event creation, and persistent tracking in a secure Flask-based web application.