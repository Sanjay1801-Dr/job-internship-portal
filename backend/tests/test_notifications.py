import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.application import Application, ApplicationStatus
from app.models.company import Company
from app.models.job import Job
from app.models.internship import Internship
from app.models.notification import Notification, NotificationType
from app.models.notification_preference import NotificationPreference
from app.models.user import User, UserRole
from app.schemas.application import JobApplicationCreate, InternshipApplicationCreate
from app.schemas.notification import NotificationPreferenceUpdate
from app.services.application_service import application_service
from app.services.email_service import email_service
from app.services.job_service import job_service
from app.services.internship_service import internship_service
from app.services.notification_service import NotificationService
from app.services.admin_service import admin_service


@pytest.fixture(scope="function")
def app_db():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSession()
    email_service.clear_sent_emails()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        email_service.clear_sent_emails()


@pytest.fixture(scope="function")
def client(app_db: Session):
    def override_get_db():
        try:
            yield app_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()


def make_user(
    db: Session,
    email: str,
    role: UserRole = UserRole.JOB_SEEKER,
    full_name: str = "Test User",
    company_id: int = None,
) -> User:
    user = User(
        email=email,
        full_name=full_name,
        password_hash=hash_password("Secret123!"),
        role=role,
        is_active=True,
        is_verified=True,
        company_id=company_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth_header(user: User) -> dict:
    token = create_access_token(subject=user.id, role=user.role.value, email=user.email)
    return {"Authorization": f"Bearer {token}"}


def make_company(db: Session, name: str = "TechCorp") -> Company:
    company = Company(
        name=name,
        description="A great tech company",
        industry="Technology",
        is_active=True,
    )
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


def make_job(db: Session, company_id: int, title: str = "Backend Engineer") -> Job:
    job = Job(
        company_id=company_id,
        title=title,
        description="Build awesome APIs",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="MID",
        is_active=True,
        is_published=True,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def make_internship(db: Session, company_id: int, title: str = "AI Intern") -> Internship:
    internship = Internship(
        company_id=company_id,
        title=title,
        description="Learn and build ML pipelines",
        location="Remote",
        duration="3 Months",
        internship_type="SUMMER",
        is_active=True,
        is_published=True,
    )
    db.add(internship)
    db.commit()
    db.refresh(internship)
    return internship


# =============================================================================
# 1. NOTIFICATION CREATION & ATTRIBUTES
# =============================================================================

def test_notification_creation_in_app(app_db: Session):
    user = make_user(app_db, "user1@example.com")
    notif = NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.APPLICATION_SUBMITTED,
        title="Application Submitted",
        message="Your application was received.",
        related_entity_type="APPLICATION",
        related_entity_id=42,
    )
    assert notif is not None
    assert notif.id is not None
    assert notif.user_id == user.id
    assert notif.notification_type == NotificationType.APPLICATION_SUBMITTED
    assert notif.title == "Application Submitted"
    assert notif.message == "Your application was received."
    assert notif.related_entity_type == "APPLICATION"
    assert notif.related_entity_id == 42
    assert notif.is_read is False
    assert notif.read_at is None
    assert notif.created_at is not None


def test_notification_cascade_delete(app_db: Session):
    user = make_user(app_db, "cascade@example.com")
    NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.SYSTEM,
        title="Welcome",
        message="Welcome to the portal.",
    )
    assert app_db.query(Notification).filter(Notification.user_id == user.id).count() == 1
    assert app_db.query(NotificationPreference).filter(NotificationPreference.user_id == user.id).count() == 1

    app_db.delete(user)
    app_db.commit()

    assert app_db.query(Notification).filter(Notification.user_id == user.id).count() == 0
    assert app_db.query(NotificationPreference).filter(NotificationPreference.user_id == user.id).count() == 0


# =============================================================================
# 2. READ / UNREAD STATE MANAGEMENT
# =============================================================================

def test_unread_count_endpoint(client: TestClient, app_db: Session):
    user = make_user(app_db, "count@example.com")
    headers = auth_header(user)

    res = client.get("/api/v1/notifications/unread-count", headers=headers)
    assert res.status_code == 200
    assert res.json()["unread_count"] == 0

    NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.SYSTEM,
        title="Test 1",
        message="Msg 1",
    )
    NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.SYSTEM,
        title="Test 2",
        message="Msg 2",
    )

    res = client.get("/api/v1/notifications/unread-count", headers=headers)
    assert res.status_code == 200
    assert res.json()["unread_count"] == 2


def test_mark_single_notification_read(client: TestClient, app_db: Session):
    user = make_user(app_db, "readsingle@example.com")
    headers = auth_header(user)

    notif = NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.SYSTEM,
        title="Read Me",
        message="Content",
    )
    assert notif.is_read is False

    res = client.patch(f"/api/v1/notifications/{notif.id}/read", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["is_read"] is True
    assert data["read_at"] is not None

    app_db.refresh(notif)
    assert notif.is_read is True


def test_mark_notification_already_read(client: TestClient, app_db: Session):
    user = make_user(app_db, "alreadyread@example.com")
    headers = auth_header(user)

    notif = NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.SYSTEM,
        title="First Read",
        message="Content",
    )
    client.patch(f"/api/v1/notifications/{notif.id}/read", headers=headers)
    
    # Second read call should be idempotent and succeed
    res = client.patch(f"/api/v1/notifications/{notif.id}/read", headers=headers)
    assert res.status_code == 200
    assert res.json()["is_read"] is True


def test_mark_all_read(client: TestClient, app_db: Session):
    user = make_user(app_db, "markall@example.com")
    headers = auth_header(user)

    for i in range(3):
        NotificationService.create_notification(
            db=app_db,
            user_id=user.id,
            notification_type=NotificationType.SYSTEM,
            title=f"Notif {i}",
            message="Content",
        )

    res = client.post("/api/v1/notifications/mark-all-read", headers=headers)
    assert res.status_code == 200
    assert res.json()["marked_read_count"] == 3

    res_count = client.get("/api/v1/notifications/unread-count", headers=headers)
    assert res_count.json()["unread_count"] == 0


# =============================================================================
# 3. PAGINATION & FILTERING
# =============================================================================

def test_notification_pagination(client: TestClient, app_db: Session):
    user = make_user(app_db, "paging@example.com")
    headers = auth_header(user)

    for i in range(15):
        NotificationService.create_notification(
            db=app_db,
            user_id=user.id,
            notification_type=NotificationType.SYSTEM,
            title=f"Item {i}",
            message=f"Msg {i}",
        )

    res = client.get("/api/v1/notifications?page=1&page_size=5", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data["items"]) == 5
    assert data["total"] == 15
    assert data["page"] == 1
    assert data["page_size"] == 5

    res_page2 = client.get("/api/v1/notifications?page=2&page_size=5", headers=headers)
    assert len(res_page2.json()["items"]) == 5


def test_notification_ordering_newest_first(client: TestClient, app_db: Session):
    user = make_user(app_db, "order@example.com")
    headers = auth_header(user)

    n1 = NotificationService.create_notification(
        db=app_db, user_id=user.id, notification_type=NotificationType.SYSTEM, title="First", message="1"
    )
    n2 = NotificationService.create_notification(
        db=app_db, user_id=user.id, notification_type=NotificationType.SYSTEM, title="Second", message="2"
    )

    res = client.get("/api/v1/notifications", headers=headers)
    assert res.status_code == 200
    items = res.json()["items"]
    assert items[0]["id"] == n2.id
    assert items[1]["id"] == n1.id


def test_notification_unread_filter(client: TestClient, app_db: Session):
    user = make_user(app_db, "unreadfilter@example.com")
    headers = auth_header(user)

    n1 = NotificationService.create_notification(
        db=app_db, user_id=user.id, notification_type=NotificationType.SYSTEM, title="Unread", message="1"
    )
    n2 = NotificationService.create_notification(
        db=app_db, user_id=user.id, notification_type=NotificationType.SYSTEM, title="Read", message="2"
    )
    NotificationService.mark_as_read(app_db, user.id, n2.id)

    res_all = client.get("/api/v1/notifications", headers=headers)
    assert res_all.json()["total"] == 2

    res_unread = client.get("/api/v1/notifications?unread_only=true", headers=headers)
    data = res_unread.json()
    assert data["total"] == 1
    assert data["items"][0]["id"] == n1.id


def test_notification_type_filter(client: TestClient, app_db: Session):
    user = make_user(app_db, "typefilter@example.com")
    headers = auth_header(user)

    NotificationService.create_notification(
        db=app_db, user_id=user.id, notification_type=NotificationType.APPLICATION_SUBMITTED, title="App", message="1"
    )
    NotificationService.create_notification(
        db=app_db, user_id=user.id, notification_type=NotificationType.JOB_PUBLISHED, title="Job", message="2"
    )

    res = client.get("/api/v1/notifications?type=APPLICATION_SUBMITTED", headers=headers)
    data = res.json()
    assert data["total"] == 1
    assert data["items"][0]["notification_type"] == "APPLICATION_SUBMITTED"


# =============================================================================
# 4. PREFERENCES MANAGEMENT
# =============================================================================

def test_get_default_preferences(client: TestClient, app_db: Session):
    user = make_user(app_db, "prefdefault@example.com")
    headers = auth_header(user)

    res = client.get("/api/v1/notification-preferences", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["in_app_application_updates"] is True
    assert data["in_app_recommendations"] is True
    assert data["in_app_recruiter_activity"] is True
    assert data["in_app_system"] is True
    assert data["email_application_updates"] is True
    assert data["email_recommendations"] is False
    assert data["email_recruiter_activity"] is True
    assert data["email_system"] is True


def test_update_preferences(client: TestClient, app_db: Session):
    user = make_user(app_db, "prefupdate@example.com")
    headers = auth_header(user)

    update_payload = {
        "in_app_recommendations": False,
        "email_recommendations": True,
        "email_application_updates": False,
    }
    res = client.put("/api/v1/notification-preferences", json=update_payload, headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["in_app_recommendations"] is False
    assert data["email_recommendations"] is True
    assert data["email_application_updates"] is False
    assert data["in_app_application_updates"] is True  # preserved default


def test_in_app_preference_suppression(app_db: Session):
    user = make_user(app_db, "suppressinapp@example.com")
    # Disable application updates in-app
    NotificationService.update_preferences(
        app_db, user.id, NotificationPreferenceUpdate(in_app_application_updates=False)
    )

    notif = NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.APPLICATION_SUBMITTED,
        title="App Submitted",
        message="Submitted",
    )
    assert notif is None
    assert app_db.query(Notification).filter(Notification.user_id == user.id).count() == 0


def test_security_notification_cannot_be_disabled(app_db: Session):
    user = make_user(app_db, "securityalert@example.com")
    # Disable all notifications
    NotificationService.update_preferences(
        app_db,
        user.id,
        NotificationPreferenceUpdate(
            in_app_system=False,
            in_app_application_updates=False,
            email_system=False,
        )
    )

    notif = NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.SECURITY,
        title="Security Alert",
        message="Password changed",
        force_security=True,
    )
    assert notif is not None
    assert notif.notification_type == NotificationType.SECURITY
    assert app_db.query(Notification).filter(Notification.user_id == user.id).count() == 1


# =============================================================================
# 5. APPLICATION LIFECYCLE EVENT INTEGRATION
# =============================================================================

def test_application_submitted_creates_candidate_notification(app_db: Session):
    company = make_company(app_db, "AlphaCorp")
    candidate = make_user(app_db, "cand1@example.com", UserRole.JOB_SEEKER, "Alice")
    job = make_job(app_db, company.id, "Full Stack Lead")

    payload = JobApplicationCreate(cover_letter="Interested in this role.")
    app = application_service.apply_to_job(app_db, job.id, candidate, payload)
    assert app is not None

    notifs = app_db.query(Notification).filter(Notification.user_id == candidate.id).all()
    assert len(notifs) == 1
    assert notifs[0].notification_type == NotificationType.APPLICATION_SUBMITTED
    assert "Full Stack Lead" in notifs[0].message
    assert "AlphaCorp" in notifs[0].message
    assert notifs[0].related_entity_type == "APPLICATION"
    assert notifs[0].related_entity_id == app.id


def test_application_submitted_creates_recruiter_notification(app_db: Session):
    company = make_company(app_db, "BetaCorp")
    recruiter = make_user(app_db, "rec1@betacorp.com", UserRole.RECRUITER, "Bob Recruiter", company_id=company.id)
    candidate = make_user(app_db, "cand2@example.com", UserRole.JOB_SEEKER, "Charlie")
    job = make_job(app_db, company.id, "DevOps Engineer")

    payload = JobApplicationCreate(cover_letter="Here is my application.")
    app = application_service.apply_to_job(app_db, job.id, candidate, payload)
    assert app is not None

    recruiter_notifs = app_db.query(Notification).filter(Notification.user_id == recruiter.id).all()
    assert len(recruiter_notifs) == 1
    assert recruiter_notifs[0].notification_type == NotificationType.NEW_APPLICATION_RECEIVED
    assert "Charlie" in recruiter_notifs[0].message
    assert "DevOps Engineer" in recruiter_notifs[0].message


def test_application_submitted_recruiter_company_isolation(app_db: Session):
    company1 = make_company(app_db, "Company1")
    company2 = make_company(app_db, "Company2")
    recruiter1 = make_user(app_db, "rec1@comp1.com", UserRole.RECRUITER, "R1", company_id=company1.id)
    recruiter2 = make_user(app_db, "rec2@comp2.com", UserRole.RECRUITER, "R2", company_id=company2.id)
    candidate = make_user(app_db, "candidate@example.com", UserRole.JOB_SEEKER, "Dan")
    job = make_job(app_db, company1.id, "Frontend Dev")

    application_service.apply_to_job(app_db, job.id, candidate, JobApplicationCreate(cover_letter="Hi"))

    # Recruiter 1 received notification
    assert app_db.query(Notification).filter(Notification.user_id == recruiter1.id).count() == 1
    # Recruiter 2 (different company) received NO notification
    assert app_db.query(Notification).filter(Notification.user_id == recruiter2.id).count() == 0


def test_internship_application_creates_notifications(app_db: Session):
    company = make_company(app_db, "InternHiringCorp")
    recruiter = make_user(app_db, "rec@intern.com", UserRole.RECRUITER, "Recruiter", company_id=company.id)
    candidate = make_user(app_db, "student@example.com", UserRole.JOB_SEEKER, "Student A")
    internship = make_internship(app_db, company.id, "Data Science Intern")

    payload = InternshipApplicationCreate(cover_letter="Eager to learn")
    app = application_service.apply_to_internship(app_db, internship.id, candidate, payload)
    assert app is not None

    # Candidate notification
    cand_notifs = app_db.query(Notification).filter(Notification.user_id == candidate.id).all()
    assert len(cand_notifs) == 1
    assert "Data Science Intern" in cand_notifs[0].message

    # Recruiter notification
    rec_notifs = app_db.query(Notification).filter(Notification.user_id == recruiter.id).all()
    assert len(rec_notifs) == 1
    assert "Student A" in rec_notifs[0].message


def test_application_status_update_notifies_candidate(app_db: Session):
    company = make_company(app_db, "StatusCorp")
    recruiter = make_user(app_db, "rec@statuscorp.com", UserRole.RECRUITER, "Reviewer", company_id=company.id)
    candidate = make_user(app_db, "cand_status@example.com", UserRole.JOB_SEEKER, "Eva")
    job = make_job(app_db, company.id, "Cloud Architect")

    app = application_service.apply_to_job(app_db, job.id, candidate, JobApplicationCreate(cover_letter="Cover"))

    # Status update to SHORTLISTED
    application_service.update_application_status(
        db=app_db,
        application_id=app.id,
        new_status=ApplicationStatus.SHORTLISTED,
        user=recruiter,
        comment="Strong profile, advancing to shortlist.",
    )

    cand_notifs = (
        app_db.query(Notification)
        .filter(Notification.user_id == candidate.id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    assert len(cand_notifs) == 2  # 1: submitted, 2: status changed
    latest = cand_notifs[0]
    assert latest.notification_type == NotificationType.APPLICATION_STATUS_CHANGED
    assert "SHORTLISTED" in latest.message
    assert "Cloud Architect" in latest.message


def test_application_withdrawn_notifies_candidate_and_recruiter(app_db: Session):
    company = make_company(app_db, "WithdrawCorp")
    recruiter = make_user(app_db, "rec@withdrawcorp.com", UserRole.RECRUITER, "Hiring Mgr", company_id=company.id)
    candidate = make_user(app_db, "cand_withdraw@example.com", UserRole.JOB_SEEKER, "Frank")
    job = make_job(app_db, company.id, "QA Engineer")

    app = application_service.apply_to_job(app_db, job.id, candidate, JobApplicationCreate(cover_letter="Hi"))

    application_service.withdraw_application(
        db=app_db,
        application_id=app.id,
        user=candidate,
        reason="Accepted another offer",
    )

    # Candidate confirmation
    cand_notifs = app_db.query(Notification).filter(
        Notification.user_id == candidate.id,
        Notification.notification_type == NotificationType.APPLICATION_WITHDRAWN
    ).all()
    assert len(cand_notifs) == 1
    assert "withdrawn" in cand_notifs[0].message.lower()

    # Recruiter notification
    rec_notifs = app_db.query(Notification).filter(
        Notification.user_id == recruiter.id,
        Notification.notification_type == NotificationType.APPLICATION_WITHDRAWN
    ).all()
    assert len(rec_notifs) == 1
    assert "Frank" in rec_notifs[0].message


# =============================================================================
# 6. JOB & INTERNSHIP LIFECYCLE NOTIFICATIONS
# =============================================================================

def test_job_lifecycle_notification(app_db: Session):
    company = make_company(app_db, "PostingCorp")
    recruiter = make_user(app_db, "rec@postingcorp.com", UserRole.RECRUITER, "Poster", company_id=company.id)
    job = make_job(app_db, company.id, "Mobile Engineer")

    job_service.set_published_status(app_db, job, is_published=True)

    notifs = app_db.query(Notification).filter(
        Notification.user_id == recruiter.id,
        Notification.notification_type == NotificationType.JOB_PUBLISHED
    ).all()
    assert len(notifs) == 1
    assert "Mobile Engineer" in notifs[0].message


def test_internship_lifecycle_notification(app_db: Session):
    company = make_company(app_db, "InternCo")
    recruiter = make_user(app_db, "rec@internco.com", UserRole.RECRUITER, "Cohort Lead", company_id=company.id)
    internship = make_internship(app_db, company.id, "Product Intern")

    internship_service.set_published_status(app_db, internship, is_published=True)

    notifs = app_db.query(Notification).filter(
        Notification.user_id == recruiter.id,
        Notification.notification_type == NotificationType.INTERNSHIP_PUBLISHED
    ).all()
    assert len(notifs) == 1
    assert "Product Intern" in notifs[0].message


# =============================================================================
# 7. ADMIN SECURITY NOTIFICATIONS
# =============================================================================

def test_admin_user_status_deactivation_creates_security_notification(app_db: Session):
    admin = make_user(app_db, "admin@careerpulse.com", UserRole.ADMIN, "Super Admin")
    target_user = make_user(app_db, "target@example.com", UserRole.JOB_SEEKER, "Target Candidate")

    admin_service.update_user_status(
        db=app_db,
        target_user_id=target_user.id,
        is_active=False,
        current_admin=admin,
    )

    notifs = app_db.query(Notification).filter(
        Notification.user_id == target_user.id,
        Notification.notification_type == NotificationType.SECURITY
    ).all()
    assert len(notifs) == 1
    assert "deactivated" in notifs[0].message


# =============================================================================
# 8. EMAIL SERVICE & TEMPLATES
# =============================================================================

def test_email_service_dev_mode_simulation():
    email_service.clear_sent_emails()
    delivered = email_service.send_email(
        recipient_email="test@example.com",
        subject="Test Subject",
        text_body="Test message body",
        event_type="TEST_EVENT",
    )
    assert delivered is True
    sent = email_service.get_sent_emails()
    assert len(sent) == 1
    assert sent[0]["recipient_email"] == "test@example.com"
    assert sent[0]["event_type"] == "TEST_EVENT"
    assert sent[0]["subject"] == "Test Subject"


def test_email_service_invalid_recipient_handled():
    email_service.clear_sent_emails()
    delivered = email_service.send_email(
        recipient_email="",
        subject="No Recipient",
        text_body="Empty",
    )
    assert delivered is False
    assert len(email_service.get_sent_emails()) == 0


def test_email_templates_render_content():
    # 1. application_submitted
    ctx1 = {"user_name": "Alice", "posting_title": "Python Dev", "company_name": "Acme"}
    res1 = email_service.render_template("application_submitted", ctx1)
    assert "Python Dev" in res1["subject"]
    assert "Acme" in res1["text_body"]
    assert "Alice" in res1["html_body"]

    # 2. application_status_changed
    ctx2 = {"user_name": "Bob", "posting_title": "React Dev", "company_name": "Beta", "new_status": "INTERVIEW", "comment": "See you Monday"}
    res2 = email_service.render_template("application_status_changed", ctx2)
    assert "INTERVIEW" in res2["subject"]
    assert "See you Monday" in res2["text_body"]

    # 3. new_application_received
    ctx3 = {"user_name": "Recruiter", "candidate_name": "Charlie", "posting_title": "Backend Lead"}
    res3 = email_service.render_template("new_application_received", ctx3)
    assert "Charlie" in res3["subject"]
    assert "Backend Lead" in res3["html_body"]

    # 4. application_withdrawn
    ctx4 = {"user_name": "Dave", "posting_title": "Go Dev", "company_name": "Gamma", "is_recruiter": False}
    res4 = email_service.render_template("application_withdrawn", ctx4)
    assert "Confirmation" in res4["subject"]

    # 5. security_alert
    ctx5 = {"user_name": "Eve", "alert_message": "Account was deactivated."}
    res5 = email_service.render_template("security_alert", ctx5)
    assert "Security Alert" in res5["subject"]
    assert "Account was deactivated" in res5["text_body"]


def test_email_preference_suppression(app_db: Session):
    user = make_user(app_db, "suppressemail@example.com")
    # Suppress email for application updates
    NotificationService.update_preferences(
        app_db, user.id, NotificationPreferenceUpdate(email_application_updates=False)
    )

    email_service.clear_sent_emails()
    NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.APPLICATION_SUBMITTED,
        title="App Submitted",
        message="Message",
        recipient_user=user,
    )
    # Email should NOT be sent
    assert len(email_service.get_sent_emails()) == 0


def test_security_email_cannot_be_suppressed(app_db: Session):
    user = make_user(app_db, "secemail@example.com")
    # Turn off all email preferences
    NotificationService.update_preferences(
        app_db, user.id, NotificationPreferenceUpdate(email_system=False)
    )

    email_service.clear_sent_emails()
    NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.SECURITY,
        title="Security Notice",
        message="Alert details",
        recipient_user=user,
        force_security=True,
    )
    assert len(email_service.get_sent_emails()) == 1
    assert email_service.get_sent_emails()[0]["event_type"] == NotificationType.SECURITY


# =============================================================================
# 9. SECURITY & CROSS-USER ISOLATION
# =============================================================================

def test_unauthenticated_notification_endpoints_rejected(client: TestClient):
    assert client.get("/api/v1/notifications").status_code == 401
    assert client.get("/api/v1/notifications/unread-count").status_code == 401
    assert client.get("/api/v1/notifications/1").status_code == 401
    assert client.patch("/api/v1/notifications/1/read").status_code == 401
    assert client.post("/api/v1/notifications/mark-all-read").status_code == 401
    assert client.get("/api/v1/notification-preferences").status_code == 401
    assert client.put("/api/v1/notification-preferences", json={}).status_code == 401


def test_cross_user_notification_access_forbidden(client: TestClient, app_db: Session):
    user_a = make_user(app_db, "usera@example.com")
    user_b = make_user(app_db, "userb@example.com")

    notif_b = NotificationService.create_notification(
        db=app_db,
        user_id=user_b.id,
        notification_type=NotificationType.SYSTEM,
        title="Private to B",
        message="Confidential",
    )

    headers_a = auth_header(user_a)
    # User A tries to view User B's notification
    res_get = client.get(f"/api/v1/notifications/{notif_b.id}", headers=headers_a)
    assert res_get.status_code == 403

    # User A tries to mark User B's notification read
    res_patch = client.patch(f"/api/v1/notifications/{notif_b.id}/read", headers=headers_a)
    assert res_patch.status_code == 403


def test_notification_nonexistent_returns_404(client: TestClient, app_db: Session):
    user = make_user(app_db, "user404@example.com")
    headers = auth_header(user)

    res = client.get("/api/v1/notifications/999999", headers=headers)
    assert res.status_code == 404
    assert "not found" in res.json()["detail"].lower()


def test_empty_notifications_list(client: TestClient, app_db: Session):
    user = make_user(app_db, "empty@example.com")
    headers = auth_header(user)

    res = client.get("/api/v1/notifications", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["items"] == []
    assert data["total"] == 0
    assert data["unread_count"] == 0


def test_get_notification_owner_success(client: TestClient, app_db: Session):
    user = make_user(app_db, "singleowner@example.com")
    headers = auth_header(user)

    notif = NotificationService.create_notification(
        db=app_db,
        user_id=user.id,
        notification_type=NotificationType.SYSTEM,
        title="Owner Test",
        message="Message details",
        related_entity_type="JOB",
        related_entity_id=99,
    )

    res = client.get(f"/api/v1/notifications/{notif.id}", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == notif.id
    assert data["title"] == "Owner Test"
    assert data["related_entity_type"] == "JOB"
    assert data["related_entity_id"] == 99


def test_mark_all_read_when_none_unread(client: TestClient, app_db: Session):
    user = make_user(app_db, "nounread@example.com")
    headers = auth_header(user)

    res = client.post("/api/v1/notifications/mark-all-read", headers=headers)
    assert res.status_code == 200
    assert res.json()["marked_read_count"] == 0
