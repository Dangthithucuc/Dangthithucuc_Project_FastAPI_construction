from app.db.database import SessionLocal
from app.models import User, ConstructionSite, SiteMember, WorkItem
from app.utils.security import hash_password


def seed_data():
    db = SessionLocal()

    try:
        # User mẫu
        user1 = User(
            email="thucuc@gmail.com",
            password_hash=hash_password("123456"),
            full_name="thucuc",
            role="ADMIN",
            is_active=True
        )

        user2 = User(
            email="user@gmail.com",
            password_hash=hash_password("123456"),
            full_name="Nguyen Van A",
            role="USER",
            is_active=True
        )

        db.add_all([user1, user2])
        db.commit()

        db.refresh(user1)
        db.refresh(user2)

        # Công trình mẫu
        site = ConstructionSite(
            name="Công trình nhà ở",
            description="Công trình xây dựng nhà ở",
            owner_id=user1.id
        )

        db.add(site)
        db.commit()
        db.refresh(site)

        # Thành viên công trình
        member = SiteMember(
            site_id=site.id,
            user_id=user2.id,
            role="MEMBER"
        )

        db.add(member)

        # Hạng mục thi công
        work_item = WorkItem(
            site_id=site.id,
            title="Xây móng",
            description="Thi công phần móng công trình",
            assignee_id=user2.id,
            status="TODO",
            priority="HIGH"
        )

        db.add(work_item)

        db.commit()

        print("Seed data successfully!")

    except Exception as e:
        db.rollback()
        print("Seed data failed:", e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_data()