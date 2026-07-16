"""Ensure analytics tables exist and are seeded on every backend startup.

init.sql only runs when the PostgreSQL Docker volume is first created.
If the volume already existed before analytics tables were added, the tables
will be missing and chat queries about sales/departments will fail silently.
"""

import logging
from datetime import datetime

from sqlalchemy import inspect

from app.db.database import SessionLocal, engine
from app.models.analytics import AnalyticsBase, Department, Employee, Sales

logger = logging.getLogger(__name__)

DEPARTMENTS = [
    ("Engineering", 500000.00, 25),
    ("Marketing", 200000.00, 10),
    ("Sales", 300000.00, 15),
    ("HR", 150000.00, 5),
    ("Finance", 250000.00, 8),
]

EMPLOYEES = [
    ("Alice Johnson", "Engineering", "Senior Engineer", 95000.00, "2022-01-15"),
    ("Bob Smith", "Engineering", "Backend Developer", 75000.00, "2022-03-01"),
    ("Charlie Brown", "Engineering", "Frontend Developer", 70000.00, "2023-02-10"),
    ("Diana Prince", "Marketing", "Marketing Manager", 80000.00, "2021-06-20"),
    ("Evan Wright", "Marketing", "Content Strategist", 55000.00, "2023-01-05"),
    ("Fiona Green", "Sales", "Sales Representative", 60000.00, "2022-08-15"),
    ("George King", "Sales", "Sales Lead", 85000.00, "2021-11-01"),
    ("Hannah Lee", "HR", "HR Specialist", 50000.00, "2023-03-12"),
    ("Ian Gray", "Finance", "Financial Analyst", 65000.00, "2022-05-18"),
    ("Jane Doe", "Finance", "Finance Manager", 90000.00, "2021-09-01"),
]

SALES = [
    ("Q1", 2026, 45200000000.00, "Jakarta"),
    ("Q1", 2026, 23100000000.00, "Surabaya"),
    ("Q2", 2026, 48900000000.00, "Jakarta"),
    ("Q2", 2026, 25700000000.00, "Surabaya"),
    ("Q3", 2026, 52100000000.00, "Jakarta"),
    ("Q4", 2026, 58300000000.00, "Jakarta"),
]


def ensure_analytics_tables() -> dict:
    """Create analytics tables if missing and seed sample data if empty."""
    AnalyticsBase.metadata.create_all(bind=engine)

    db = SessionLocal()
    stats = {"departments": 0, "employees": 0, "sales": 0, "seeded": False}

    try:
        inspector = inspect(engine)
        existing = set(inspector.get_table_names())

        for table in ("departments", "employees", "sales"):
            if table not in existing:
                logger.warning("Analytics table '%s' was missing — created via SQLAlchemy", table)

        dept_count = db.query(Department).count()
        emp_count = db.query(Employee).count()
        sales_count = db.query(Sales).count()

        if dept_count == 0:
            for name, budget, headcount in DEPARTMENTS:
                db.add(Department(name=name, budget=budget, headcount=headcount))
            stats["seeded"] = True
            logger.info("Seeded %d departments", len(DEPARTMENTS))

        if emp_count == 0:
            for name, dept, position, salary, hire_date in EMPLOYEES:
                db.add(
                    Employee(
                        name=name,
                        department=dept,
                        position=position,
                        salary=salary,
                        hire_date=datetime.strptime(hire_date, "%Y-%m-%d"),
                        is_active=True,
                    )
                )
            stats["seeded"] = True
            logger.info("Seeded %d employees", len(EMPLOYEES))

        if sales_count == 0:
            for quarter, year, amount, region in SALES:
                db.add(
                    Sales(
                        quarter=quarter,
                        year=year,
                        total_amount=amount,
                        region=region,
                    )
                )
            stats["seeded"] = True
            logger.info("Seeded %d sales records", len(SALES))

        db.commit()

        stats["departments"] = db.query(Department).count()
        stats["employees"] = db.query(Employee).count()
        stats["sales"] = db.query(Sales).count()

        logger.info(
            "Analytics ready: %d departments, %d employees, %d sales rows",
            stats["departments"],
            stats["employees"],
            stats["sales"],
        )
    except Exception as exc:
        db.rollback()
        logger.error("Analytics seed failed: %s", exc)
        raise
    finally:
        db.close()

    return stats
