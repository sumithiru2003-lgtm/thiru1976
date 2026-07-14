"""
Idempotent seed data script for user creation.

Creates five users (one per role) with default credentials matching architecture contract.
Checks username uniqueness before inserting to ensure idempotency.
"""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.domain.enums import UserRole
from app.domain.models import User, get_session_factory
from app.services.auth_service import AuthService


def seed_users(session: Session | None = None, auth_service: AuthService | None = None) -> None:
    """
    Seed five users with default credentials.
    
    Idempotent: checks username existence before inserting.
    
    Default credentials:
    - Admin: admin@example.com / admin123 (role: manager)
    - Operator: operator@example.com / operator123 (role: operator)
    - Data Steward: steward@example.com / steward123 (role: data_steward)
    - Audit Reviewer: auditor@example.com / auditor123 (role: audit_reviewer)
    - Support Admin: support@example.com / support123 (role: support_admin)
    
    Args:
        session: SQLAlchemy session (optional, creates new session if None)
        auth_service: AuthService instance (optional, creates new instance if None)
    """
    # Initialize database if calling standalone (without session)
    if session is None:
        from app.domain.models import init_db
        init_db()
    
    # Create session if not provided
    should_close_session = False
    if session is None:
        session_factory = get_session_factory()
        session = session_factory()
        should_close_session = True
    
    try:
        # Create auth service if not provided
        if auth_service is None:
            from app.config import get_settings
            settings = get_settings()
            auth_service = AuthService(session, settings.jwt_secret)
        
        # Define seed users
        seed_users_data = [
            {
                "id": "user_manager_001",
                "username": "admin@example.com",
                "password": "admin123",
                "role": UserRole.MANAGER.value,
            },
            {
                "id": "user_operator_001",
                "username": "operator@example.com",
                "password": "operator123",
                "role": UserRole.OPERATOR.value,
            },
            {
                "id": "user_steward_001",
                "username": "steward@example.com",
                "password": "steward123",
                "role": UserRole.DATA_STEWARD.value,
            },
            {
                "id": "user_auditor_001",
                "username": "auditor@example.com",
                "password": "auditor123",
                "role": UserRole.AUDIT_REVIEWER.value,
            },
            {
                "id": "user_support_001",
                "username": "support@example.com",
                "password": "support123",
                "role": UserRole.SUPPORT_ADMIN.value,
            },
        ]
        
        created_count = 0
        skipped_count = 0
        
        for user_data in seed_users_data:
            # Check if user already exists
            existing_user = session.query(User).filter(User.username == user_data["username"]).first()
            
            if existing_user:
                skipped_count += 1
                continue
            
            # Create new user with hashed password
            now = datetime.now(timezone.utc).isoformat()
            password_hash = auth_service.hash_password(user_data["password"])
            
            user = User(
                id=user_data["id"],
                username=user_data["username"],
                password_hash=password_hash,
                role=user_data["role"],
                created_at=now,
                updated_at=now,
            )
            
            session.add(user)
            created_count += 1
        
        # Commit changes
        if created_count > 0:
            session.commit()
            print(f"Seed data: created {created_count} users")
        
        if skipped_count > 0:
            print(f"Seed data: skipped {skipped_count} existing users")
        
        if created_count == 0 and skipped_count == 0:
            print("Seed data: no users to create")
    
    except Exception as e:
        session.rollback()
        raise e
    finally:
        if should_close_session:
            session.close()


def main():
    """
    CLI entrypoint for seed script.
    
    Usage: python -m app.seed
    """
    from app.domain.models import init_db
    
    # Initialize database schema
    init_db()
    
    # Seed users
    seed_users()
    
    print("\nDefault credentials:")
    print("  Admin:          admin@example.com / admin123")
    print("  Operator:       operator@example.com / operator123")
    print("  Data Steward:   steward@example.com / steward123")
    print("  Audit Reviewer: auditor@example.com / auditor123")
    print("  Support Admin:  support@example.com / support123")


if __name__ == "__main__":
    main()
