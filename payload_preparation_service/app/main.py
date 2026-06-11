
from typing import List

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import ContentDetail, Subscriber, SubscriberContentAssignment, WeeklyFlattenedSendPayload


def get_latest_assignment_per_subscriber(db: Session) -> List[dict]:
    """
    For each unique subscriber_id in subscriber_content_assignment,
    return the latest assignment (by id).

    Returns: List of dicts with {assignment_id, subscriber_id, content_id, assignment_date}
    """
    try:
        subq = db.query(
            func.max(SubscriberContentAssignment.id).label("latest_assignment_id")
        ).group_by(SubscriberContentAssignment.subscriber_id).subquery()

        latest_rows = db.query(SubscriberContentAssignment).filter(
            SubscriberContentAssignment.id.in_(db.query(subq.c.latest_assignment_id))
        ).all()

        return [
            {
                "subscriber_id": r.subscriber_id,
                "content_id": r.content_id
            }
            for r in latest_rows
        ]
    except Exception as e:
        print(f"Error fetching latest assignments per subscriber: {e}")
        return []


def get_enriched_latest_assignments(db: Session, latest: List) -> List[dict]:
    """
    Uses latest assignments per subscriber and enriches each record with:
      - subscriber_email (from Subscriber table)
      - context_text (from ContentDetail table)

    Returns list of dicts with keys: assignment_id, subscriber_id, subscriber_email,
    content_id, context_text, assignment_date
    """
    try:
        if not latest:
            return []

        # Collect all subscriber_ids and content_ids to batch-query
        subscriber_ids = {r["subscriber_id"] for r in latest}
        content_ids = {r["content_id"] for r in latest}

        subscribers = (
            db.query(Subscriber.id, Subscriber.email)
            .filter(Subscriber.id.in_(list(subscriber_ids)))
            .all()
        )
        contents = (
            db.query(ContentDetail.id, ContentDetail.content_text)
            .filter(ContentDetail.id.in_(list(content_ids)))
            .all()
        )

        # Map ids to values
        sub_map = {s.id: s.email for s in subscribers}
        content_map = {c.id: c.content_text for c in contents}

        enriched = []
        for r in latest:
            enriched.append(
                {
                    "subscriber_id": r["subscriber_id"],
                    "subscriber_email": sub_map.get(r["subscriber_id"]),
                    "content_text": content_map.get(r["content_id"]),
                }
            )

        return enriched
    except Exception as e:
        print(f"Error enriching latest assignments: {e}")
        return []
    
def populate_weekly_flattened_send_payload(db: Session, enriched_data: list[dict]):
    """
    Deletes all rows from weekly_flattened_send_payload and inserts new enriched data.
    Each dict in enriched_data should have: subscriber_id, subscriber_email, content_text
    """
    try:
        db.query(WeeklyFlattenedSendPayload).delete()
        db.commit()

        rows = [
            WeeklyFlattenedSendPayload(
                subscriber_id=item["subscriber_id"],
                subscriber_email=item["subscriber_email"],
                content_text=item["content_text"]
            )
            for item in enriched_data
        ]
        db.add_all(rows)
        db.commit()
        print(f"Inserted {len(rows)} rows into weekly_flattened_send_payload.")
    except Exception as e:
        db.rollback()
        print(f"Error populating weekly_flattened_send_payload: {e}")

def run_payload_preparation_workflow(db: Session):
        """
        Orchestrates the payload preparation process:
            1. Gets enriched latest assignments
            2. Populates the weekly_flattened_send_payload table
        """
        latest_assignments = get_latest_assignment_per_subscriber(db)
        if not latest_assignments:
                print("No latest assignments found. Nothing to insert.")
                return
        enriched = get_enriched_latest_assignments(db, latest_assignments)
        if not enriched:
                print("No enriched assignments found. Nothing to insert.")
                return
        populate_weekly_flattened_send_payload(db, enriched)
        print("Payload preparation workflow completed.")

if __name__ == "__main__":
    db = SessionLocal()
    run_payload_preparation_workflow(db)
