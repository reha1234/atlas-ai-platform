from datetime import datetime

from sqlalchemy import Column, DateTime, Numeric, String, Boolean, Integer
from sqlalchemy.orm import declarative_base

AnalyticsBase = declarative_base()


class Employee(AnalyticsBase):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    department = Column(String(100), nullable=False)
    position = Column(String(100), nullable=False)
    salary = Column(Numeric(10, 2), nullable=False)
    hire_date = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True)


class Department(AnalyticsBase):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    budget = Column(Numeric(12, 2), nullable=False)
    headcount = Column(Integer, default=0)


class Sales(AnalyticsBase):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True)
    quarter = Column(String(10), nullable=False)
    year = Column(Integer, nullable=False)
    total_amount = Column(Numeric(15, 2), nullable=False)
    region = Column(String(50), nullable=False)
