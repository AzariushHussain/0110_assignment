"""Run from backend with 'uv run src/seed.py' after migrating the database."""
import argparse
from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from backend.core.config import get_settings
from backend.core.database import get_engine
from backend.models import Client, Inquiry, InquiryStatus, Message, ProjectType, Sender, Studio
from backend.services.auth import hasher


def seed(db: Session, password: str, *, reset: bool = False):
    if reset:
        # Delete in dependency order. Keep sequences advancing so old tokens
        # cannot identify replacement accounts by a reused ID.
        for model in (Message, Inquiry, Client, Studio):
            db.execute(delete(model))
    elif db.scalar(select(Client.id).where(func.lower(Client.email) == "maya@example.org")):
        raise ValueError("Demo email already in use. No records changed.")

    clients = [
        Client(name=name, email=email, phone=phone, password_hash=hasher.hash(password))
        for name, email, phone in [
            ("Maya Rao", "maya@example.org", "0000000001"),
            ("Kabir Shah", "kabir@example.org", "0000000002"),
        ]
    ]
    studios = [
        Studio(name=name, email=email, minimum_budget=minimum,
               project_types=types, password_hash=hasher.hash(password))
        for name, email, minimum, types in [
            ("Courtyard Studio", "courtyard@example.org", 500000,
             [ProjectType.RESIDENTIAL, ProjectType.HOSPITALITY]),
            ("North Works", "northworks@example.org", 1500000,
             [ProjectType.COMMERCIAL, ProjectType.INDUSTRIAL]),
            ("Arc Practice", "arc@example.org", 2000000,
             [ProjectType.HEALTHCARE, ProjectType.INSTITUTIONAL]),
        ]
    ]
    db.add_all(clients + studios)
    now = datetime.now(UTC)
    briefs = [
        (0, 0, ProjectType.RESIDENTIAL, "Pune", 800000, InquiryStatus.REPLIED,
         "Redesign a two-bedroom flat with a home office.", "Can you send a floor plan?"),
        (1, 1, ProjectType.COMMERCIAL, "Mumbai", 3000000, InquiryStatus.PROPOSAL_SENT,
         "Fit out a 40-seat office.", "We have sent a proposal for the office fit-out."),
        (1, 0, ProjectType.HOSPITALITY, "Goa", 350000, InquiryStatus.DECLINED,
         "Refresh the guesthouse lobby.", "We cannot take this on within the budget."),
        (0, 2, ProjectType.INSTITUTIONAL, "Kochi", 4000000, InquiryStatus.NEW,
         "Design a library extension.", None),
        (1, 2, ProjectType.HEALTHCARE, "Chennai", 2500000, InquiryStatus.REPLIED,
         "Plan a neighbourhood clinic.", "How many consulting rooms do you need?"),
        (0, 1, ProjectType.INDUSTRIAL, "Surat", 6000000, InquiryStatus.NEW,
         "Expand a textile workshop.", None),
    ]
    for i, (owner, recipient, kind, city, budget, status, description, reply) in enumerate(briefs):
        created = now - timedelta(days=i + 1)
        inquiry = Inquiry(
            client=clients[owner], studio=studios[recipient], project_type=kind,
            city=city, budget=budget, timeline=f"{i + 2} months", description=description,
            status=status, created_at=created,
        )
        if status == InquiryStatus.PROPOSAL_SENT:
            inquiry.contact_shared_at = created + timedelta(hours=6)
        if reply:
            inquiry.messages = [
                Message(sender=Sender.CLIENT, body=description, created_at=created),
                Message(sender=Sender.STUDIO, body=reply, created_at=created + timedelta(hours=i + 1)),
            ]
        db.add(inquiry)
    db.flush()
    return [account.email for account in clients], [account.email for account in studios]


def main():
    parser = argparse.ArgumentParser(description="Populate a migrated development database.")
    parser.add_argument("--reset", action="store_true",
                        help="Delete ALL messages, inquiries, clients and studios before seeding")
    args = parser.parse_args()
    engine = get_engine()
    if get_settings().app_env.lower() not in {"development", "dev", "local", "test"}:
        parser.error("Seeding is restricted to local, development and test environments.")
    if args.reset:
        print(f"Delete all application data in {engine.url.database} on {engine.url.host}?")
        if input("Type RESET to continue: ") != "RESET":
            parser.exit(message="Cancelled. No changes made.\n")
    password = token_urlsafe(12)
    try:
        with Session(engine) as db, db.begin():
            clients, studios = seed(db, password, reset=args.reset)
    except ValueError as error:
        parser.error(str(error))
    print("Clients:", ", ".join(clients))
    print("Studios:", ", ".join(studios))
    print("Demo password:", password)


if __name__ == "__main__":
    main()
