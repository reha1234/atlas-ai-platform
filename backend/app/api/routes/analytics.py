from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


class DepartmentStatsResponse(BaseModel):
    name: str
    headcount: int
    budget: float
    avg_salary: float


class AnalyticsSummaryResponse(BaseModel):
    total_employees: int
    total_departments: int
    total_budget: float
    avg_salary: float
    departments: list[DepartmentStatsResponse]


class EmployeeResponse(BaseModel):
    id: int
    name: str
    position: str
    salary: float
    hire_date: str | None


@router.get(
    "/summary",
    response_model=AnalyticsSummaryResponse,
    summary="Get company analytics summary",
)
def get_analytics_summary() -> AnalyticsSummaryResponse:
    service = AnalyticsService()
    summary = service.get_summary()
    return AnalyticsSummaryResponse(
        total_employees=summary.total_employees,
        total_departments=summary.total_departments,
        total_budget=summary.total_budget,
        avg_salary=summary.avg_salary,
        departments=[
            DepartmentStatsResponse(
                name=d.name,
                headcount=d.headcount,
                budget=d.budget,
                avg_salary=d.avg_salary,
            )
            for d in summary.departments
        ],
    )


@router.get(
    "/departments/{department}/employees",
    response_model=list[EmployeeResponse],
    summary="List employees in a department",
)
def get_employees_by_department(department: str) -> list[EmployeeResponse]:
    service = AnalyticsService()
    employees = service.get_employees_by_department(department)
    if not employees:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No employees found in department: {department}",
        )
    return [EmployeeResponse(**e) for e in employees]
