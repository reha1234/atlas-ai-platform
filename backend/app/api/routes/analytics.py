from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.services.analytics_service import AnalyticsService
from app.services.sales_service import SalesService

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


class SalesRegionResponse(BaseModel):
    region: str
    total_amount: float


class SalesQuarterResponse(BaseModel):
    quarter: str
    year: int
    total_amount: float
    regions: list[SalesRegionResponse]


@router.get(
    "/sales/{quarter}/{year}",
    response_model=SalesQuarterResponse,
    summary="Get sales data for a quarter",
)
def get_quarter_sales(quarter: str, year: int) -> SalesQuarterResponse:
    service = SalesService()
    data = service.get_quarter_sales(quarter.upper(), year)
    return SalesQuarterResponse(
        quarter=data.quarter,
        year=data.year,
        total_amount=data.total_amount,
        regions=[
            SalesRegionResponse(**r) for r in data.regions
        ],
    )
