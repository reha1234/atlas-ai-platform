import re
from dataclasses import dataclass

from sqlalchemy import func

from app.db.database import SessionLocal
from app.models.analytics import Sales
from app.services.cache_service import CacheService


@dataclass
class QuarterSales:
    quarter: str
    year: int
    total_amount: float
    regions: list[dict]


class SalesService:
    """Query PostgreSQL sales table for business analytics."""

    def __init__(self) -> None:
        self.db = SessionLocal()
        self.cache = CacheService(ttl=600)

    @staticmethod
    def _parse_quarter(query: str) -> str | None:
        match = re.search(r"\bq([1-4])\b", query, re.IGNORECASE)
        return f"Q{match.group(1).upper()}" if match else None

    @staticmethod
    def _parse_year(query: str) -> int | None:
        match = re.search(r"\b(20\d{2})\b", query)
        return int(match.group(1)) if match else None

    def get_quarter_sales(self, quarter: str, year: int) -> QuarterSales:
        cache_key = f"sales:{quarter}:{year}"
        cached = self.cache.get(cache_key)
        if cached:
            return QuarterSales(
                quarter=cached["quarter"],
                year=cached["year"],
                total_amount=cached["total_amount"],
                regions=cached["regions"],
            )

        rows = (
            self.db.query(Sales)
            .filter(Sales.quarter == quarter, Sales.year == year)
            .all()
        )

        if not rows:
            return QuarterSales(
                quarter=quarter, year=year, total_amount=0, regions=[]
            )

        regions = [
            {
                "region": r.region,
                "total_amount": float(r.total_amount),
            }
            for r in rows
        ]
        total = sum(r["total_amount"] for r in regions)

        result = QuarterSales(
            quarter=quarter,
            year=year,
            total_amount=total,
            regions=regions,
        )

        self.cache.set(
            cache_key,
            {
                "quarter": quarter,
                "year": year,
                "total_amount": total,
                "regions": regions,
            },
        )
        return result

    def get_total_sales(self, year: int | None = None) -> dict:
        q = self.db.query(func.sum(Sales.total_amount))
        if year:
            q = q.filter(Sales.year == year)
        total = float(q.scalar() or 0)
        return {"year": year, "total_amount": total}

    def query_context(self, query: str) -> str:
        """Build natural-language context from sales data based on the question."""
        quarter = self._parse_quarter(query)
        year = self._parse_year(query) or 2026

        if quarter:
            data = self.get_quarter_sales(quarter, year)
            if data.total_amount == 0:
                return ""
            lines = [
                f"Sales Data — {data.quarter} {data.year}:",
                f"Total: Rp {data.total_amount:,.0f}",
                "",
                "Breakdown by region:",
            ]
            for r in data.regions:
                lines.append(
                    f"- {r['region']}: Rp {r['total_amount']:,.0f}"
                )
            lines.append(
                f"\nSQL equivalent: SELECT region, total_amount FROM sales "
                f"WHERE quarter='{quarter}' AND year={year}"
            )
            return "\n".join(lines)

        if year:
            total_data = self.get_total_sales(year)
            if total_data["total_amount"] == 0:
                return ""
            return (
                f"Total sales {year}: Rp {total_data['total_amount']:,.0f}\n"
                f"SQL: SELECT SUM(total_amount) FROM sales WHERE year={year}"
            )

        total_data = self.get_total_sales()
        return f"Total sales (all time): Rp {total_data['total_amount']:,.0f}"
