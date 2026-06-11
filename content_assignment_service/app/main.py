from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from app.models import ContentDetail, Subscriber, SubscriberContentAssignment


def get_latest_content_details(db: Session) -> list[dict]:
    """
    Get the latest content details for each unique combination of 
    (genre, english_level, preferred_language).
    
    Returns: List of dicts with {id, genre, english_level, preferred_language, content_text}
    """
    try:
        # Subquery to get latest id for each unique combination
        subquery = db.query(
            func.max(ContentDetail.id).label('latest_id')
        ).group_by(
            ContentDetail.genre,
            ContentDetail.english_level,
            ContentDetail.preferred_language
        ).subquery()
        
        # Join with subquery to get full rows
        latest_contents = db.query(ContentDetail).filter(
            ContentDetail.id.in_(
                db.query(subquery.c.latest_id)
            )
        ).all()
        
        return [
            {
                "id": c.id,
                "genre": c.genre,
                "english_level": c.english_level,
                "preferred_language": c.preferred_language,
                "content_text": c.content_text,
                "created_at": c.created_at
            }
            for c in latest_contents
        ]
    except Exception as e:
        print(f"Error fetching latest content details: {e}")
        return []


def get_active_subscribers(db: Session) -> list[dict]:
    """
    Query all active users from subscribers table.
    
    Returns: List of dicts with {id, email, genre, english_level, preferred_language, status}
    """
    try:
        active_users = db.query(Subscriber).filter(
            Subscriber.status == "active"
        ).all()
        
        return [
            {
                "id": u.id,
                "email": u.email,
                "genre": u.genre,
                "english_level": u.english_level,
                "preferred_language": u.preferred_language,
                "status": u.status,
                "subscribed_at": u.subscribed_at
            }
            for u in active_users
        ]
    except Exception as e:
        print(f"Error fetching active subscribers: {e}")
        return []


def match_content_with_users(db: Session) -> list[dict]:
    """
    Match content_details with subscriber details based on genre, 
    english_level, and preferred_language.
    
    Returns: List of dicts with {subscriber_id, content_id, email, genre, 
             english_level, preferred_language}
    """
    try:
        # Join subscribers with content_details on matching attributes
        matches = db.query(
            Subscriber.id.label('subscriber_id'),
            ContentDetail.id.label('content_id'),
            Subscriber.email,
            Subscriber.genre,
            Subscriber.english_level,
            Subscriber.preferred_language
        ).join(
            ContentDetail,
            and_(
                ContentDetail.genre == Subscriber.genre,
                ContentDetail.english_level == Subscriber.english_level,
                ContentDetail.preferred_language == Subscriber.preferred_language
            )
        ).filter(
            Subscriber.status == "active"
        ).all()
        
        return [
            {
                "subscriber_id": m.subscriber_id,
                "content_id": m.content_id,
            }
            for m in matches
        ]
    except Exception as e:
        print(f"Error matching content with users: {e}")
        return []


def populate_subscriber_content_assignment(db: Session, matches: list[dict]) -> dict:
    """
    Populate the subscriber_content_assignment table with matched subscriber-content pairs.
    
    Args:
        db: SQLAlchemy Session
        matches: List of dicts with {subscriber_id, content_id} from match_content_with_users()
    
    Returns: Dict with {success: bool, inserted: int, error: str or None}
    """
    try:
        # Create assignment records from matches
        assignments = [
            SubscriberContentAssignment(
                subscriber_id=match["subscriber_id"],
                content_id=match["content_id"]
            )
            for match in matches
        ]
        
        # Bulk insert
        db.add_all(assignments)
        db.commit()
        
        return {
            "success": True,
            "inserted": len(assignments),
            "error": None
        }
    except Exception as e:
        db.rollback()
        error_msg = f"Error populating subscriber_content_assignment: {e}"
        print(error_msg)
        return {
            "success": False,
            "inserted": 0,
            "error": error_msg
        }
    finally:
        db.close()

def run_content_assignment_workflow():
    """
    Main workflow: Get latest content, get active users, match them, and populate assignments.
    """
    from app.db import SessionLocal
    
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("Starting Content Assignment Workflow")
        print("=" * 60)
        
        # Step 1: Get latest content details
        print("\n[1/4] Fetching latest content details...")
        latest_contents = get_latest_content_details(db)
        print(f"✓ Found {len(latest_contents)} unique content combinations")
        for content in latest_contents[:3]:
            print(f"  - ID: {content['id']}, Genre: {content['genre']}, "
                  f"Level: {content['english_level']}, Lang: {content['preferred_language']}")
        if len(latest_contents) > 3:
            print(f"  ... and {len(latest_contents) - 3} more")
        
        # Step 2: Get active subscribers
        print("\n[2/4] Fetching active subscribers...")
        active_subscribers = get_active_subscribers(db)
        print(f"✓ Found {len(active_subscribers)} active subscribers")
        for user in active_subscribers[:3]:
            print(f"  - ID: {user['id']}, Email: {user['email']}, "
                  f"Genre: {user['genre']}, Level: {user['english_level']}")
        if len(active_subscribers) > 3:
            print(f"  ... and {len(active_subscribers) - 3} more")
        
        # Step 3: Match content with users
        print("\n[3/4] Matching content with subscribers...")
        matches = match_content_with_users(db)
        print(f"✓ Found {len(matches)} subscriber-content matches")
        for match in matches[:3]:
            print(f"  - Subscriber {match['subscriber_id']} → Content {match['content_id']}")
        if len(matches) > 3:
            print(f"  ... and {len(matches) - 3} more")
        
        # Step 4: Populate subscriber_content_assignment table
        print("\n[4/4] Populating subscriber_content_assignment table...")
        result = populate_subscriber_content_assignment(db, matches)
        
        if result["success"]:
            print(f"✓ Successfully inserted {result['inserted']} assignments")
        else:
            print(f"✗ Failed to insert assignments: {result['error']}")
        
        print("\n" + "=" * 60)
        print("Workflow Complete")
        print("=" * 60)
        
        return result
        
    except Exception as e:
        print(f"\n✗ Workflow error: {e}")
        return {"success": False, "inserted": 0, "error": str(e)}
    finally:
        if db:
            db.close()


if __name__ == "__main__":
    run_content_assignment_workflow()
    