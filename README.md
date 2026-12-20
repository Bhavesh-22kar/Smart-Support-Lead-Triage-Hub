# 🚀 Smart Support & Lead Triage Hub

### AI-Powered Customer Inquiry Classification and Support Management System

Smart Support & Lead Triage Hub is an AI-powered web application designed to automate customer inquiry management using Generative AI. It analyzes incoming customer messages, automatically classifies inquiries, determines their urgency, generates suggested replies, and organizes them into a centralized dashboard.

The system helps businesses manage customer support requests efficiently, prioritize urgent inquiries, and reduce manual work through AI-driven automation.

---

## 🌟 Key Features

### 1. Customer Inquiry Submission
- Simple and user-friendly inquiry submission form.
- Collects customer name, email address, phone number, and message.
- Validates customer information before submission.
- Sends inquiry data to the FastAPI backend.

### 2. AI-Powered Inquiry Classification
- Uses Google Gemini API to analyze customer messages.
- Automatically categorizes inquiries into:
  - Sales
  - Support
  - Appointment
  - Billing
  - Spam
- Identifies the urgency level:
  - Low
  - Medium
  - High

### 3. AI-Generated Suggested Replies
- Generates professional and polite customer response suggestions.
- Creates context-aware replies based on the inquiry.
- Helps support teams respond faster.

### 4. Centralized Inquiry Dashboard
- Displays all submitted customer inquiries.
- Shows category, urgency, suggested reply, and status.
- Provides an organized view of customer requests.

### 5. Inquiry Status Management
- New
- Reviewed
- Resolved

Support teams can update inquiry statuses as requests progress.

### 6. Search and Filtering
- Search inquiries using customer information.
- Filter inquiries by category and status.
- Quickly identify important customer requests.

### 7. Fallback and Error Handling
- Handles Gemini API failures and unavailable responses.
- Uses a fallback classification when AI analysis fails.
- Marks inquiries as **Needs Manual Review**.
- Preserves inquiry information for manual processing.
- Prevents AI service failures from interrupting the application.

### 8. Database Persistence
- Stores customer inquiries and AI-generated results in Supabase PostgreSQL.
- Maintains inquiry history.
- Preserves records across application refreshes.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| AI Integration | Google Gemini API |
| Database | Supabase PostgreSQL |
| ORM | SQLAlchemy |
| API Communication | REST API |
| Data Validation | Pydantic |
| Environment Management | Python-dotenv |
| HTTP Requests | Requests |
| Version Control | Git and GitHub |
| Deployment | FastAPI Cloud and Streamlit Community Cloud |

---

## 🏗️ System Architecture

The application follows a frontend-backend architecture integrated with an external Generative AI service and a cloud database.

```text
              CUSTOMER
                  |
                  |
                  v
       STREAMLIT FRONTEND
          (Web Interface)
                  |
                  |
             REST API
                  |
                  v
          FASTAPI BACKEND
                  |
          +-------+-------+
          |               |
          v               v
      GEMINI AI       SUPABASE
          |           DATABASE
          |
          v
    AI CLASSIFICATION
          |
          v
    URGENCY DETECTION
          |
          v
    SUGGESTED REPLY
          |
          v
      SAVE RESULTS
          |
          v
     DASHBOARD DISPLAY
```

### Application Workflow

1. Customer submits an inquiry through the Streamlit interface.
2. Streamlit sends the inquiry to the FastAPI backend.
3. FastAPI validates the submitted information.
4. The backend sends the customer message to Google Gemini API.
5. Gemini analyzes the inquiry and returns structured JSON containing category, urgency, summary, and suggested reply.
6. FastAPI validates the AI response.
7. The inquiry and analysis results are stored in Supabase PostgreSQL.
8. The dashboard retrieves and displays the saved information.
9. Support staff can review inquiries and update their status.

If AI analysis is unavailable, the application uses a fallback response and marks the inquiry for manual review.

---

## 📁 Project Structure

```text
Smart-Support-Lead-Triage-Hub/
│
├── backend/
│   ├── main.py
│   ├── ai_service.py
│   ├── database.py
│   ├── models.py
│   └── test_gemini.py
│
├── frontend/
│   └── app.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation and Setup

Follow these steps to run the project locally.

### Prerequisites

Install the following:

- Python 3.11 or later
- Git
- VS Code
- Google Gemini API Key
- Supabase Account

### Step 1: Clone the Repository

```bash
git clone https://github.com/Bhavesh-22kar/Smart-Support-Lead-Triage-Hub.git
```

Navigate to the project directory:

```bash
cd Smart-Support-Lead-Triage-Hub
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_BACKUP_MODEL=gemini-3.8-flash

DATABASE_URL=postgresql+psycopg2://username:password@host:5432/postgres
```

Replace the placeholder values with your actual credentials.

**Important:** Never upload your `.env` file or API keys to GitHub.

### Step 5: Configure Supabase Database

Create a Supabase project and execute the following SQL query in the Supabase SQL Editor:

```sql
CREATE TABLE IF NOT EXISTS inquiries (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    email VARCHAR(150),
    phone VARCHAR(20),
    message TEXT NOT NULL,
    category VARCHAR(50) DEFAULT 'Needs Manual Review',
    urgency VARCHAR(20) DEFAULT 'Medium',
    summary TEXT,
    suggested_reply TEXT,
    status VARCHAR(20) DEFAULT 'New',
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

Configure the Supabase PostgreSQL connection string in your `.env` file.

### Step 6: Start the Backend

From the project root directory, run:

```bash
uvicorn main:app --app-dir backend --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 7: Start the Frontend

Open another terminal and activate the virtual environment.

Run:

```bash
streamlit run frontend/app.py
```

The Streamlit application will open in your browser.

---

## 🔗 REST API Endpoints

The FastAPI backend provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check backend availability |
| POST | `/api/inquiries` | Submit and analyze a customer inquiry |
| GET | `/api/inquiries` | Retrieve all inquiries |
| GET | `/api/inquiries/{inquiry_id}` | Retrieve a specific inquiry |
| PATCH | `/api/inquiries/{inquiry_id}/status` | Update inquiry status |
| GET | `/api/dashboard/stats` | Retrieve dashboard statistics |

Interactive API documentation is available through FastAPI Swagger UI at `/docs`.

---

## 🤖 AI Processing

The project integrates Google's Gemini API to perform intelligent customer inquiry analysis.

For every submitted inquiry, the AI generates structured information:

| Output | Description |
|---|---|
| Category | Identifies the type of customer inquiry |
| Urgency | Determines the priority level |
| Summary | Provides a short summary of the inquiry |
| Suggested Reply | Generates a professional response |

### Supported Categories

- Sales
- Support
- Appointment
- Billing
- Spam

### Urgency Levels

- High
- Medium
- Low

### Fallback Mechanism

When the Gemini API is unavailable, returns an invalid response, or encounters an error, the application uses a predefined fallback response.

The inquiry is retained and marked as:

`Needs Manual Review`

This ensures that customer inquiries are not dependent entirely on AI availability.

---

## 🗄️ Database Design

The application uses Supabase PostgreSQL for persistent data storage.

### Inquiries Table

| Column | Data Type | Description |
|---|---|---|
| id | BIGINT | Primary key |
| customer_name | VARCHAR | Customer name |
| email | VARCHAR | Customer email |
| phone | VARCHAR | Customer phone number |
| message | TEXT | Customer inquiry |
| category | VARCHAR | AI-assigned category |
| urgency | VARCHAR | AI-assigned urgency |
| summary | TEXT | AI-generated summary |
| suggested_reply | TEXT | AI-generated reply |
| status | VARCHAR | Inquiry processing status |
| created_at | TIMESTAMPTZ | Inquiry creation timestamp |

---

## ☁️ Deployment

The project is deployed using cloud-based services.

| Component | Platform |
|---|---|
| Source Code | GitHub |
| Backend API | FastAPI Cloud |
| Frontend Application | Streamlit Community Cloud |
| Database | Supabase PostgreSQL |
| AI Service | Google Gemini API |

### Live Application

- **Frontend:** [Add Your Streamlit Application URL]
- **Backend API:** [Add Your FastAPI Cloud URL]
- **API Documentation:** [Add Your Backend URL]/docs
- **GitHub Repository:** https://github.com/Bhavesh-22kar/Smart-Support-Lead-Triage-Hub

---

## 🔐 Security

- API credentials are managed through environment variables.
- `.env` files are excluded from Git tracking.
- Database credentials are not stored in source code.
- Backend validates incoming customer data.
- AI-generated responses are validated before being stored.

---

## 🚀 Future Enhancements

- User authentication and role-based access control.
- Email notifications for high-priority inquiries.
- Advanced analytics and reporting dashboard.
- Customer interaction history.
- AI-powered sentiment analysis.
- Automated inquiry assignment to support agents.
- Integration with CRM platforms.
- Improved AI classification using custom machine learning models.

---

## 🎯 Project Objectives

1. Automate customer inquiry classification using Generative AI.
2. Identify urgent customer requests efficiently.
3. Generate suggested responses to improve support productivity.
4. Centralize customer inquiries in a single dashboard.
5. Maintain structured inquiry records using cloud database technology.
6. Provide reliable processing through fallback mechanisms.

---

## 👨‍💻 Developer

**Bhavesh Baviskar**

Master of Computer Applications (MCA)

GitHub: [Bhavesh-22kar](https://github.com/Bhavesh-22kar)

Project: Smart Support & Lead Triage Hub

---

## 📄 License

This project is developed for educational and internship purposes.

---

⭐ If you find this project interesting, consider giving the repository a star!
