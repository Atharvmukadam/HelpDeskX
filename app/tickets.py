
from datetime import timezone

from sqlalchemy.orm import Session

from app.models import Ticket


def ticket_to_dict(ticket):

    created_at = ticket.created_at

    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    return {
        "ticket_id": ticket.ticket_id,
        "username": ticket.username,
        "title": ticket.title,
        "description": ticket.description,
        "category": ticket.category,
        "priority": ticket.priority,
        "status": ticket.status,
        "created_at": created_at.isoformat()
    }


def create_ticket(db: Session, username, ticket_data):

    ticket = Ticket(
        username=username,
        title=ticket_data.title,
        description=ticket_data.description,
        category=ticket_data.category,
        priority=ticket_data.priority,
        status="Open"
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    return ticket_to_dict(ticket)


def get_user_tickets(db: Session, username):

    tickets = (
        db.query(Ticket)
        .filter(Ticket.username == username)
        .order_by(Ticket.ticket_id)
        .all()
    )

    return [
        ticket_to_dict(ticket)
        for ticket in tickets
    ]


def get_ticket_by_id(db: Session, ticket_id, username):

    ticket = (
        db.query(Ticket)
        .filter(
            Ticket.ticket_id == ticket_id,
            Ticket.username == username
        )
        .first()
    )

    if not ticket:
        return None

    return ticket_to_dict(ticket)
