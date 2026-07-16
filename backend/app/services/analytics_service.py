from dataclasses import dataclass, asdict

from sqlalchemy import func

from app.db.database import SessionLocal
from app.models.analytics import Department, Employee
from app.services.cache_service import CacheService


@dataclass
class DepartmentStats:
    name: str
    headcount: int
    budget: float
    avg_salary: float


@dataclass
class AnalyticsSummary:
    total_employees: int
    total_departments: int
    total_budget: float
    avg_salary: float
    departments: list[DepartmentStats]


class AnalyticsService:
    """Query PostgreSQL for business analytics data.

    Uses Redis cache to avoid repeated heavy queries.
    This service demonstrates using PostgreSQL as a Single Source of Truth
    for data analytics and decision-making support.
    """

    CACHE_KEY = "analytics:summary"

    def __init__(self) -> None:
        self.db = SessionLocal()
        self.cache = CacheService(ttl=600)

    def get_summary(self) -> AnalyticsSummary:
        cached = self.cache.get(self.CACHE_KEY)
        if cached:
            return AnalyticsSummary(
                total_employees=cached["total_employees"],
                total_departments=cached["total_departments"],
                total_budget=cached["total_budget"],
                avg_salary=cached["avg_salary"],
                departments=[
                    DepartmentStats(**d) for d in cached["departments"]
                ],
            )

        total_employees = self.db.query(
            func.count(Employee.id)
        ).scalar() or 0

        total_departments = self.db.query(
            func.count(Department.id)
        ).scalar() or 0

        total_budget = self.db.query(
            func.sum(Department.budget)
        ).scalar() or 0

        avg_salary = self.db.query(
            func.avg(Employee.salary)
        ).scalar() or 0

        dept_stats: list[DepartmentStats] = []
        departments = self.db.query(Department).all()

        for dept in departments:
            emp_count = self.db.query(
                func.count(Employee.id)
            ).filter(
                Employee.department == dept.name
            ).scalar() or 0

            avg_sal = self.db.query(
                func.avg(Employee.salary)
            ).filter(
                Employee.department == dept.name
            ).scalar() or 0

            dept_stats.append(
                DepartmentStats(
                    name=dept.name,
                    headcount=emp_count,
                    budget=float(dept.budget),
                    avg_salary=float(avg_sal),
                )
            )

        summary = AnalyticsSummary(
            total_employees=total_employees,
            total_departments=total_departments,
            total_budget=float(total_budget),
            avg_salary=float(avg_salary),
            departments=dept_stats,
        )

        self.cache.set(
            self.CACHE_KEY,
            {
                "total_employees": summary.total_employees,
                "total_departments": summary.total_departments,
                "total_budget": summary.total_budget,
                "avg_salary": summary.avg_salary,
                "departments": [asdict(d) for d in summary.departments],
            },
        )

        return summary

    def get_employees_by_department(self, department: str) -> list[dict]:
        employees = (
            self.db.query(Employee)
            .filter(Employee.department == department)
            .all()
        )
        return [
            {
                "id": e.id,
                "name": e.name,
                "position": e.position,
                "salary": float(e.salary),
                "hire_date": e.hire_date.isoformat() if e.hire_date else None,
            }
            for e in employees
        ]
