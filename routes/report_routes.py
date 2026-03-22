from flask import Blueprint, request, jsonify
from config import reports_collection, db
from models.report_model import create_report
from services.ocr_service import extract_text
from services.storage_service import save_file
from services.ai_service import generate_summary
from utils.auth import admin_required

import os
from datetime import datetime


# ✅ Blueprint
report_bp = Blueprint("report", __name__, url_prefix="/api")

UPLOAD_FOLDER = "uploads/reports"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ✅ Dropdown collection
dropdowns_collection = db["dropdowns"]


# --------------------------------------------------
# Dropdown helper
# --------------------------------------------------
def update_dropdown(field, value):
    if not value:
        return

    existing = dropdowns_collection.find_one({"field": field})

    if existing:
        if value not in existing["values"]:
            dropdowns_collection.update_one(
                {"field": field},
                {"$push": {"values": value}}
            )
    else:
        dropdowns_collection.insert_one({
            "field": field,
            "values": [value]
        })


# --------------------------------------------------
# Upload Report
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
        "report_date",
        "division"
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    if reports_collection.find_one({"document_id": data["document_id"]}):
        return jsonify({"error": "Document ID already exists"}), 409

    file_path = save_file(file, UPLOAD_FOLDER)

    extracted_text = ""
    ai_summary = ""

    try:
        extracted_text = extract_text(file_path)

        if extracted_text.strip():
            ai_summary = generate_summary(extracted_text[:3000])

    except Exception as e:
        print("OCR error:", e)

    report = create_report({
        "document_id": data.get("document_id"),
        "report_name": data.get("report_name"),
        "report_type": data.get("report_type"),
        "division": data.get("division"),
        "equipment": data.get("equipment"),
        "prepared_by": data.get("prepared_by"),
        "report_date": data.get("report_date"),
        "summary": data.get("summary"),
        "file_path": file_path,
        "ocr_text": extracted_text,
        "ai_summary": ai_summary,
        "uploaded_at": datetime.utcnow()
    })

    reports_collection.insert_one(report)

    # dropdown learning
    update_dropdown("report_type", data.get("report_type"))
    update_dropdown("division", data.get("division"))
    update_dropdown("equipment", data.get("equipment"))

    return jsonify({"message": "Report uploaded successfully"}), 201


# --------------------------------------------------
# Get Dropdowns
# --------------------------------------------------
@report_bp.route("/dropdowns", methods=["GET"])
def get_dropdowns():

    data = list(dropdowns_collection.find({}, {"_id": 0}))

    result = {}
    for item in data:
        result[item["field"]] = item["values"]

    return jsonify(result)


# --------------------------------------------------
# Get All Reports
# --------------------------------------------------
@report_bp.route("/all-reports", methods=["GET"])
def get_all_reports():

    reports = reports_collection.find(
        {},
        {
            "_id": 0,
            "document_id": 1,
            "report_name": 1,
            "report_type": 1,
            "division": 1,
            "equipment": 1,
            "report_date": 1,
            "file_path": 1,
            "ai_summary": 1
        }
    )

    return jsonify(list(reports))


# --------------------------------------------------
# Stats
# --------------------------------------------------
@report_bp.route("/stats", methods=["GET"])
def get_stats():

    total_reports = reports_collection.count_documents({})

    return jsonify({
        "total_reports": total_reports
    })


# --------------------------------------------------
# Delete Report (ADMIN ONLY)
# --------------------------------------------------
@report_bp.route("/delete-report/<id>", methods=["DELETE"])
@admin_required
def delete_report(id):

    reports_collection.delete_one({"document_id": id})

    return jsonify({"message": "Deleted"})


# --------------------------------------------------
# Update Report
# --------------------------------------------------
@report_bp.route("/update-report/<document_id>", methods=["PUT"])
def update_report(document_id):

    data = request.json

    report = reports_collection.find_one({"document_id": document_id})

    if not report:
        return jsonify({"error": "Report not found"}), 404

    update_fields = {
        "report_name": data.get("report_name"),
        "report_type": data.get("report_type"),
        "division": data.get("division"),
        "equipment": data.get("equipment"),
        "prepared_by": data.get("prepared_by"),
        "report_date": data.get("report_date"),
        "summary": data.get("summary")
    }

    update_fields = {k: v for k, v in update_fields.items() if v is not None}

    reports_collection.update_one(
        {"document_id": document_id},
        {"$set": update_fields}
    )

    return jsonify({"message": "Updated successfully"})