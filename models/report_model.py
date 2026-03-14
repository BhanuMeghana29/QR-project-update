from datetime import datetime


def create_report(data):

    return {
        "document_id": data.get("document_id"),
        "report_name": data.get("report_name"),
        "report_type": data.get("report_type"),
        "prepared_by": data.get("prepared_by"),
        "report_date": data.get("report_date"),
        "file_path": data.get("file_path"),
        "ocr_text": data.get("ocr_text"),
        "ai_summary": data.get("ai_summary"),   # VERY IMPORTANT
        "uploaded_at": datetime.utcnow()
    }