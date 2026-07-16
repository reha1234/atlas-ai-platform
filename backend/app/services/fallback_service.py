from sqlalchemy import func

from app.db.database import SessionLocal
from app.models.analytics import Sales
from app.services.intent_service import QueryIntent


class FallbackService:
    """Build helpful responses when internal data is unavailable."""

    HR_CONTACT = "hr@atlas-company.com | Extension 100"
    HRIS_URL = "https://hris.atlas-company.com"
    ANALYTICS_URL = "https://analytics.atlas-company.com"

    KNOWLEDGE_DOCS = [
        "hr_handbook.md — kebijakan HR, prosedur cuti, benefits",
        "sop_leave_policy.md — SOP cuti tahunan, sakit, darurat",
        "sop_security.md — kebijakan keamanan informasi",
        "engineering_guidelines.md — panduan engineering",
    ]

    def list_available_sales(self) -> list[dict]:
        db = SessionLocal()
        try:
            rows = (
                db.query(
                    Sales.quarter,
                    Sales.year,
                    func.sum(Sales.total_amount).label("total"),
                )
                .group_by(Sales.quarter, Sales.year)
                .order_by(Sales.year.desc(), Sales.quarter)
                .all()
            )
            return [
                {
                    "quarter": r.quarter,
                    "year": r.year,
                    "total_amount": float(r.total),
                }
                for r in rows
            ]
        finally:
            db.close()

    def build_knowledge_fallback(self, query: str) -> str:
        docs = "\n".join(f"  - {d}" for d in self.KNOWLEDGE_DOCS)
        return (
            f"Maaf, saya tidak menemukan informasi spesifik tentang \"{query}\" "
            f"di knowledge base perusahaan.\n\n"
            f"📋 Dokumen yang tersedia di sistem:\n{docs}\n\n"
            f"💡 Saran:\n"
            f"1. Coba kata kunci: \"prosedur cuti\", \"kebijakan HR\", \"SOP keamanan\"\n"
            f"2. Hubungi HR Department: {self.HR_CONTACT}\n"
            f"3. Cek portal HRIS: {self.HRIS_URL}\n\n"
            f"Apakah saya bisa bantu dengan pertanyaan lain tentang kebijakan perusahaan?"
        )

    def build_analytics_fallback(self, query: str) -> str:
        available = self.list_available_sales()
        if available:
            lines = [
                f"- {s['quarter']} {s['year']}: Rp {s['total_amount']:,.0f}"
                for s in available
            ]
            data_section = "📊 Data penjualan yang tersedia:\n" + "\n".join(lines)
        else:
            data_section = "📊 Belum ada data penjualan di database."

        return (
            f"Maaf, saya tidak menemukan data yang Anda minta untuk \"{query}\".\n\n"
            f"{data_section}\n\n"
            f"💡 Saran:\n"
            f"1. Coba format: \"total penjualan Q1 2026\" atau \"penjualan Q2 2026\"\n"
            f"2. Data mungkin belum di-input ke sistem (periode laporan +1 bulan)\n"
            f"3. Dashboard Analytics: {self.ANALYTICS_URL}\n\n"
            f"Apakah saya bisa bantu dengan data lain yang tersedia?"
        )

    def build_web_fallback_context(self, web_context: str) -> str:
        return (
            f"Saya tidak menemukan informasi di database internal perusahaan.\n"
            f"Namun berdasarkan pencarian web:\n\n"
            f"{web_context}\n\n"
            f"⚠️ Perlu diingat: Informasi ini dari sumber eksternal dan mungkin "
            f"tidak sesuai dengan kebijakan internal perusahaan."
        )

    def build_general_fallback(self, query: str) -> str:
        return (
            f"Maaf, saya belum menemukan informasi yang relevan untuk \"{query}\".\n\n"
            f"💡 Yang bisa saya bantu:\n"
            f"- Kebijakan & SOP perusahaan (cuti, keamanan, HR)\n"
            f"- Data analytics (penjualan, karyawan, departemen)\n"
            f"- Pencarian informasi eksternal (berita, tren teknologi)\n\n"
            f"📞 Kontak HR: {self.HR_CONTACT}\n\n"
            f"Coba ajukan pertanyaan dengan kata kunci yang lebih spesifik."
        )

    def build_helpful_response(
        self,
        query: str,
        intent: QueryIntent,
        web_context: str = "",
    ) -> str:
        if web_context:
            return self.build_web_fallback_context(web_context)

        if intent == QueryIntent.KNOWLEDGE:
            return self.build_knowledge_fallback(query)
        if intent == QueryIntent.DATABASE:
            return self.build_analytics_fallback(query)
        return self.build_general_fallback(query)

    def build_llm_fallback_instructions(
        self,
        query: str,
        intent: QueryIntent,
        available_sales: list[dict] | None = None,
    ) -> str:
        """Instructions for LLM to generate a helpful fallback response."""
        sales_info = ""
        if available_sales:
            sales_info = "\n".join(
                f"- {s['quarter']} {s['year']}: Rp {s['total_amount']:,.0f}"
                for s in available_sales
            )

        return (
            f"The user asked: \"{query}\"\n"
            f"Intent: {intent.value}\n"
            f"No sufficient internal data was found.\n\n"
            f"IMPORTANT: Do NOT say 'I don't know' plainly. Instead:\n"
            f"1. Acknowledge honestly that the specific data was not found\n"
            f"2. Provide helpful suggestions and alternative resources\n"
            f"3. List available related data if any\n"
            f"4. Offer to help with related questions\n\n"
            f"Available sales data:\n{sales_info or 'None'}\n\n"
            f"HR contact: {self.HR_CONTACT}\n"
            f"HRIS portal: {self.HRIS_URL}\n"
            f"Available docs: {', '.join(self.KNOWLEDGE_DOCS)}\n\n"
            f"Format with emoji sections (📋 💡 🔗) and be helpful in Indonesian."
        )
