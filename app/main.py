
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.data import faqs, categories
from app.schemas import LoginRequest, TicketCreate
from app.users import users

from app.auth import (
    verify_password,
    create_access_token,
    verify_token
)

from app.database import Base, engine, get_db
from app import models

from app.tickets import (
    create_ticket,
    get_user_tickets,
    get_ticket_by_id
)


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="HelpDeskX API",
    description="IT Support Management System",
    version="1.0.0"
)


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to HelpDeskX",
        "status": "running"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy"
    }


# ==========================================
# PUBLIC API 1: FAQs
# ==========================================

@app.get("/api/public/faqs")
def get_faqs():
    return {
        "total": len(faqs),
        "faqs": faqs
    }


# ==========================================
# PUBLIC API 2: CATEGORIES
# ==========================================

@app.get("/api/public/categories")
def get_categories():
    return {
        "total": len(categories),
        "categories": categories
    }


# ==========================================
# AUTHENTICATION: LOGIN
# ==========================================

@app.post("/api/auth/login")
def login(request: LoginRequest):

    user = users.get(request.username)

    if not user or not verify_password(
        request.password,
        user["hashed_password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_access_token(user["username"])

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer"
    }


# ==========================================
# AUTHENTICATED API: PROFILE
# ==========================================

@app.get("/api/auth/profile")
def get_profile(
    username: str = Depends(verify_token)
):

    user = users.get(username)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "username": user["username"],
        "full_name": user["full_name"],
        "department": user["department"]
    }


# ==========================================
# CREATE SUPPORT TICKET
# ==========================================

@app.post("/api/auth/tickets", status_code=201)
def create_support_ticket(
    ticket_data: TicketCreate,
    username: str = Depends(verify_token),
    db: Session = Depends(get_db)
):

    ticket = create_ticket(
        db,
        username,
        ticket_data
    )

    return {
        "message": "Support ticket created successfully",
        "ticket": ticket
    }


# ==========================================
# GET ALL LOGGED-IN USER TICKETS
# ==========================================

@app.get("/api/auth/tickets")
def get_my_tickets(
    username: str = Depends(verify_token),
    db: Session = Depends(get_db)
):

    user_tickets = get_user_tickets(
        db,
        username
    )

    return {
        "total": len(user_tickets),
        "tickets": user_tickets
    }


# ==========================================
# GET SINGLE SUPPORT TICKET
# ==========================================

@app.get("/api/auth/tickets/{ticket_id}")
def get_ticket(
    ticket_id: int,
    username: str = Depends(verify_token),
    db: Session = Depends(get_db)
):

    ticket = get_ticket_by_id(
        db,
        ticket_id,
        username
    )

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket
