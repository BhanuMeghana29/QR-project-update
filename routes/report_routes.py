from flask import Blueprint, request, jsonify
from config import reports_collection
from models.report_model import create_report
from services.ocr_service import extract_text
from services.storage_service import save_file
from services.ai_service import generate_summary
import os
from datetime import datetime


report_bp = Blueprint("report", __name__)

UPLOAD_FOLDER = "uploads/reports"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# --------------------------------------------------
# Upload Report API
# --------------------------------------------------
@report_bp.route("/upload-report", methods=["POST"])
def upload_report():

    if "file" not in request.files:
        return jsonify({"error": "File is required"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    data = request.form

    required_fields = [
        "document_id",
        "report_name",
        "report_type",
        "prepared_by",
        "report_date"
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400


    # Prevent duplicate document ID
    if reports_collection.find_one({"document_id": data["document_id"]}):
        return jsonify({"error": "Document ID already exists"}), 409


    # Save file
    try:
        file_path = save_file(file, UPLOAD_FOLDER)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


    extracted_text = ""
    ai_summary = ""

    try:
        extracted_text = extract_text(file_path)

        if extracted_text and len(extracted_text) > 50:
            ai_summary = generate_summary(extracted_text)

    except Exception as e:
        print("Processing error:", e)


    report = create_report({
        **data,
        "file_path": file_path,
        "ocr_text": extracted_text,
        "ai_summary": ai_summary,
        "uploaded_at": datetime.utcnow()
    })


    reports_collection.insert_one(report)


    return jsonify({
        "message": "Report uploaded successfully",
        "summary_generated": bool(ai_summary)
    }), 201



# --------------------------------------------------
# Search Reports API
# --------------------------------------------------
@report_bp.route("/search", methods=["GET"])
def search_reports():

    keyword = request.args.get("q")

    if not keyword:
        return jsonify({"error": "Query parameter 'q' is required"}), 400

    regex_query = {"$regex": keyword, "$options": "i"}

    results = reports_collection.find(
        {
            "$or": [
                {"report_name": regex_query},
                {"ocr_text": regex_query}
            ]
        },
        {
            "_id": 0,
            "report_name": 1,
            "file_path": 1,
            "ai_summary": 1
        }
    )

    return jsonify(list(results)), 200



# --------------------------------------------------
# Dashboard Stats API
# --------------------------------------------------
@report_bp.route("/stats", methods=["GET"])
def get_stats():

    total_reports = reports_collection.count_documents({})

    ai_reports = reports_collection.count_documents({
        "ai_summary": {"$ne": ""}
    })

    return jsonify({
        "total_reports": total_reports,
        "ai_reports": ai_reports
    })


@report_bp.route("/delete-report/<document_id>", methods=["DELETE"])
def delete_report(document_id):

    report = reports_collection.find_one({"document_id": document_id})

    if not report:
        return jsonify({"error": "Report not found"}), 404

    file_path = report.get("file_path")

    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print("File delete error:", e)

    reports_collection.delete_one({"document_id": document_id})

    return jsonify({"message": "Report deleted successfully"})

@report_bp.route("/all-reports", methods=["GET"])
def get_all_reports():

    reports = reports_collection.find(
        {},
        {
            "_id": 0,
            "document_id": 1,
            "report_name": 1,
            "report_type": 1,
            "report_date": 1,
            "ai_summary": 1,
            "file_path": 1
        }
    )

    return jsonify(list(reports))