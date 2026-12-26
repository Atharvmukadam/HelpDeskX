# HelpDeskX – IT Support Management System

**A Python-based IT Support Management System built using FastAPI, SQLAlchemy, SQLite, HTTPX and Model Context Protocol (MCP).**

## 1. Project Overview

HelpDeskX is an IT Support Management System designed to simplify the process of reporting, managing and retrieving IT support requests.

The application provides REST APIs for employees to create support tickets, view their ticket history and access IT support information.

It also integrates a Model Context Protocol (MCP) server, exposing backend functionality as tools that AI applications can discover and use.

### Key Objectives

- Develop RESTful APIs using FastAPI.
- Implement JWT-based authentication and authorization.
- Store support tickets persistently using SQLite.
- Integrate external API communication using HTTPX.
- Expose backend functionality through FastMCP tools.
- Implement error handling and automated testing.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14.7 | Backend development |
| FastAPI | REST API development |
| SQLAlchemy | Object Relational Mapping |
| SQLite | Database persistence |
| Pydantic | Request validation |
| JWT / PyJWT | Authentication |
| HTTPX | HTTP API communication |
| FastMCP | MCP server and tool integration |
| Pytest | Automated testing |
| pytest-cov | Code coverage measurement |
| Uvicorn | ASGI application server |

## 3. System Architecture

```mermaid
flowchart TD
    A[Employee / API Client] --> B[FastAPI Backend]
    B --> C[JWT Authentication]
    B --> D[API Endpoints]
    D --> E[SQLAlchemy ORM]
    E --> F[(SQLite Database)]
    G[Python HTTPX Client] --> B
    H[AI Application / MCP Client] --> I[FastMCP Server]
    I --> G
    G --> D
```

### Architecture Components

**FastAPI Backend**
- Handles REST API requests.
- Manages authentication and ticket operations.
- Validates incoming requests.

**Authentication**
- JWT-based authentication.
- Protected endpoints require a valid bearer token.
- Ticket access is restricted to the authenticated user.

**Database Layer**
- SQLAlchemy manages database operations.
- SQLite stores support tickets.
- Ticket records persist across application restarts.

**HTTPX Client**
- Communicates with the FastAPI backend.
- Supports synchronous and asynchronous API workflows.

**MCP Server**
- Exposes backend functionality as MCP tools.
- Allows MCP-compatible clients to discover and invoke tools.

## 4. Project Structure

```text
HelpDeskX/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── tickets.py
│   ├── users.py
│   └── data.py
│
├── client/
│   ├── __init__.py
│   └── api_client.py
│
├── mcp_server/
│   ├── __init__.py
│   ├── server.py
│   └── mcp_client.py
│
├── tests/
│   └── test_main.py
│
├── .env
├── .gitignore
├── requirements.txt
├── README.md
└── helpdeskx.db
```

## 5. Core Features

### REST API Development
- Public FAQ endpoints.
- Support category endpoints.
- Employee authentication.
- User profile retrieval.
- Support ticket creation.
- Ticket listing and retrieval.

### Authentication and Authorization
- JWT bearer authentication.
- Password hashing and verification.
- Protected API endpoints.
- User-specific ticket access.

### Database Persistence
- SQLite database integration.
- SQLAlchemy ORM.
- Automatic ticket ID generation.
- Persistent ticket records.
- User-specific ticket filtering.

### Error Handling
- HTTP 400 – Bad Request.
- HTTP 401 – Authentication failure.
- HTTP 404 – Resource not found.
- HTTP 422 – Validation error.
- HTTP 500+ – Backend server errors.
- API connection and timeout error handling.

## 6. REST API Documentation

Base URL:

`http://127.0.0.1:8000`

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| GET | `/` | Welcome endpoint | No |
| GET | `/api/health` | Health check | No |
| GET | `/api/public/faqs` | Retrieve FAQs | No |
| GET | `/api/public/categories` | Retrieve categories | No |
| POST | `/api/auth/login` | User login | No |
| GET | `/api/auth/profile` | Retrieve user profile | Yes |
| POST | `/api/auth/tickets` | Create support ticket | Yes |
| GET | `/api/auth/tickets` | Retrieve user tickets | Yes |
| GET | `/api/auth/tickets/{ticket_id}` | Retrieve specific ticket | Yes |

### Example: Create Support Ticket

**Endpoint**

`POST /api/auth/tickets`

**Request Body**

```json
{
  "title": "Laptop issue",
  "description": "Laptop is running slowly.",
  "category": "Hardware",
  "priority": "High"
}
```

**Successful Response – HTTP 201**

```json
{
  "message": "Support ticket created successfully",
  "ticket": {
    "ticket_id": 1,
    "username": "admin",
    "title": "Laptop issue",
    "description": "Laptop is running slowly.",
    "category": "Hardware",
    "priority": "High",
    "status": "Open",
    "created_at": "2026-12-26T15:37:25.724742+00:00"
  }
}
```

## 7. Model Context Protocol (MCP) Integration

HelpDeskX includes an MCP server developed using FastMCP.

The MCP server exposes five tools that allow MCP-compatible clients to interact with the IT support backend.

**MCP Server URL**

`http://127.0.0.1:8001/mcp`

### Available MCP Tools

| Tool | Functionality |
|---|---|
| `get_support_faqs` | Retrieve IT support FAQs |
| `get_support_categories` | Retrieve support categories |
| `get_my_tickets` | Retrieve authenticated user's tickets |
| `get_support_ticket` | Retrieve a specific ticket |
| `create_support_ticket` | Create a new support ticket |

### MCP Workflow

1. MCP client connects to the FastMCP server.
2. Client discovers available tools.
3. Client invokes a selected tool.
4. MCP server communicates with the FastAPI backend using HTTPX.
5. Backend processes the request.
6. The result is returned to the MCP client.

## 8. Installation and Setup

### Prerequisites

- Python 3.10+
- pip
- Visual Studio Code (recommended)

### Step 1: Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd HelpDeskX
```

### Step 2: Create Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

Example:

```env
API_BASE_URL=http://127.0.0.1:8000
APP_USERNAME=admin
APP_PASSWORD=YOUR_DEMO_PASSWORD
JWT_SECRET_KEY=YOUR_SECRET_KEY
```

Use your own secure values. Never commit real secrets to GitHub.

### Step 5: Start FastAPI

```bash
uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

Swagger API documentation:

`http://127.0.0.1:8000/docs`

### Step 6: Start MCP Server

Open another terminal:

```bash
python -m mcp_server.server
```

### Step 7: Run MCP Client

Open another terminal:

```bash
python -m mcp_server.mcp_client
```

## 9. Automated Testing

HelpDeskX uses Pytest and pytest-cov for automated testing.

### Test Execution Results

| Metric | Actual Result |
|---|---:|
| Total test cases | 13 |
| Passed | 13 |
| Failed | 0 |
| Pass rate | **100%** |
| Execution time | 2.83 seconds |

### Code Coverage by Module

| Module | Coverage |
|---|---:|
| `app/__init__.py` | 100% |
| `app/auth.py` | 90% |
| `app/data.py` | 100% |
| `app/database.py` | 64% |
| `app/main.py` | 98% |
| `app/models.py` | 100% |
| `app/schemas.py` | 100% |
| `app/tickets.py` | 100% |
| `app/users.py` | 100% |
| **Overall** | **94%** |

### Test Coverage Includes

- Home and health check APIs.
- FAQ and category retrieval.
- Successful and failed authentication.
- User profile retrieval.
- Support ticket creation.
- Ticket listing and retrieval.
- Ticket not found handling.
- Invalid request validation.
- User authorization and ticket ownership.

### Run Automated Tests

```bash
python -m pytest -v
```

### Generate Code Coverage Report

```bash
python -m pytest --cov=app --cov-report=term-missing
```

## 10. Database Design

The application uses SQLite with SQLAlchemy ORM.

**Table: tickets**

| Column | Data Type |
|---|---|
| ticket_id | Integer (Primary Key) |
| username | String |
| title | String |
| description | Text |
| category | String |
| priority | String |
| status | String |
| created_at | DateTime |

The database stores ticket records persistently, allowing them to remain available after restarting FastAPI.

## 11. Future Enhancements

- Role-based access control.
- Ticket status updates and assignment.
- IT administrator dashboard.
- Database migration management.
- Additional automated integration tests.
- Docker-based deployment.
- AI-powered ticket classification.
- AI assistant integration through MCP.

## 12. Project Information

**Project:** HelpDeskX – IT Support Management System

**Category:** Backend Development / API Development / MCP Integration

**Primary Language:** Python

**Core Technologies:** FastAPI, SQLAlchemy, SQLite, HTTPX, FastMCP

**Testing:** Pytest – 13 passing tests, 94% code coverage

---

*Developed as a hands-on backend engineering project demonstrating REST API development, authentication, database persistence, API integration and Model Context Protocol.*

## Screenshots

### API Documentation
![API Documentation](screenshots/api-documentation.png)

### Ticket Creation & Management
![Ticket Creation and Management](screenshots/ticket-management.png)

### Automated Test Results
![Automated Test Results](screenshots/test-results.png)

