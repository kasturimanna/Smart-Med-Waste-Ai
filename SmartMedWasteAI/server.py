import os
import uuid
import csv
import io
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from database import get_db, init_db
from ai_model import classifier, CATEGORIES_INFO

# Initialize database schema matching research paper
init_db()

app = FastAPI(
    title="SmartMedWaste AI API",
    description="AI-Powered Biomedical Waste Management, Classification, Collection & Digital Tracking System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_no_cache_headers(request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path.startswith("/api/") or path.endswith((".css", ".js", ".html")) or path in ["/", ""]:
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

class RecordCreate(BaseModel):
    category: Optional[str] = None
    predicted_category: Optional[str] = None
    confirmed_category: Optional[str] = None
    department: Optional[str] = None
    quantity: Optional[float] = None
    confidence: Optional[float] = 95.0
    operator: Optional[str] = None
    image_url: Optional[str] = ""

class RecordUpdate(BaseModel):
    confirmed_category: Optional[str] = None
    department: Optional[str] = None
    quantity: Optional[float] = None
    operator: Optional[str] = None
    status: Optional[str] = None

class CollectionAssign(BaseModel):
    record_id: str
    department: str
    category: str
    quantity: float
    operator: str
    deadline: str
    priority: str = "Normal"

class CollectionStatusUpdate(BaseModel):
    status: str  # "In Transit" or "Collected"
    operator: Optional[str] = None

class RobotDispatch(BaseModel):
    department: str
    task_id: str

# Autonomous Mobile Robot (AMR) Virtual State
robot_state = {
    "robot_id": "AMR-UNIT-01",
    "model": "SmartMedWaste AMR Carrier (Fusion CAD Concept)",
    "battery_pct": 84,
    "compartment_fill_pct": 45,
    "current_zone": "Floor 2 · Main Corridor",
    "navigation_state": "Autonomous Patrol / Ready",
    "assigned_task": "None (Standby)",
    "last_ping": "Just now"
}

# ==============================================================================
# 1. AI Classification API (Layer 2)
# ==============================================================================
@app.post("/api/classify")
async def classify_waste(file: UploadFile = File(...)):
    """Step 1 & 2: Preprocess and classify waste image using MobileNetV2"""
    try:
        contents = await file.read()
        
        ext = os.path.splitext(file.filename)[1] or ".jpg"
        unique_name = f"{uuid.uuid4().hex[:10]}{ext}"
        file_path = os.path.join(UPLOAD_DIR, unique_name)
        with open(file_path, "wb") as f:
            f.write(contents)
            
        result = classifier.classify_image(contents, filename=file.filename)
        result["image_url"] = f"/uploads/{unique_name}"
        result["filename"] = file.filename
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")

class ResolveAmbiguityRequest(BaseModel):
    object_class: Optional[str] = "unknown"
    material: Optional[str] = None
    has_metal_sharp: Optional[bool] = None
    is_contaminated: Optional[bool] = None
    is_broken: Optional[bool] = None
    is_cytotoxic: Optional[bool] = None
    manual_stream: Optional[str] = None

@app.post("/api/resolve-ambiguity")
def resolve_ambiguity(req: ResolveAmbiguityRequest):
    """Resolve an ambiguous item using operator follow-up answers and the BMW rules engine"""
    try:
        from rules_engine import BiomedicalRulesEngine, WasteClassificationInput
        from ai_model import STREAM_STYLING

        # Check manual stream override first
        if req.manual_stream:
            stream_map = {
                "White Translucent Container": ("White (Translucent) - Sharps Waste", "Puncture-proof translucent container", "Autoclaving or Dry Heat Sterilization followed by shredding/mutilation"),
                "White Container": ("White (Translucent) - Sharps Waste", "Puncture-proof translucent container", "Autoclaving or Dry Heat Sterilization followed by shredding/mutilation"),
                "Red Bin": ("Red - Contaminated Recyclable Waste", "Non-chlorinated plastic red bag", "Autoclaving/Microwaving followed by shredding & recycling"),
                "Blue Container": ("Blue - Glassware & Metallic Implants", "Puncture-proof and leak-proof box with Blue marking", "Disinfection (1-2% NaOCl) or autoclaving & glass recycling"),
                "Yellow Bin": ("Yellow - Soiled & Infectious Waste", "Non-chlorinated yellow plastic bag", "Incineration in high-temperature dual-chamber incinerator"),
                "Black Bin": ("Non-Biomedical General Municipal Waste", "Black municipal refuse dustbin", "Municipal Solid Waste recycling or sanitary landfill")
            }
            cat, ctype, treat = stream_map.get(req.manual_stream, ("Specialized Biohazard Stream", "Standard Biohazard Container", "Authorized Treatment"))
            style = STREAM_STYLING.get(req.manual_stream, STREAM_STYLING["Unassigned"])
            return {
                "category": cat,
                "predicted_category": cat,
                "biomedical_category": cat,
                "disposal_stream": req.manual_stream,
                "recommended_stream": req.manual_stream,
                "recommended_bin": req.manual_stream,
                "container_type": ctype,
                "treatment_method": treat,
                "requires_confirmation": False,
                "status_label": "Verified by Operator Confirmation",
                "color": style["color"],
                "icon": style["icon"],
                "disposal_precautions": ["Follow statutory packaging, labeling, and barcoding guidelines for this stream."]
            }

        input_item = WasteClassificationInput(
            object_class=req.object_class or "unknown",
            material=req.material,
            has_metal_sharp=req.has_metal_sharp,
            is_contaminated=req.is_contaminated,
            is_broken=req.is_broken,
            is_cytotoxic=req.is_cytotoxic
        )
        decision = BiomedicalRulesEngine.evaluate(input_item)
        style = STREAM_STYLING.get(decision.bin_color, STREAM_STYLING["Unassigned"])

        return {
            "category": decision.biomedical_category,
            "predicted_category": decision.biomedical_category,
            "biomedical_category": decision.biomedical_category,
            "object_detected": decision.object_detected,
            "material": decision.material,
            "disposal_stream": decision.bin_color,
            "recommended_stream": decision.bin_color,
            "recommended_bin": decision.bin_color,
            "container_type": decision.container_type,
            "treatment_method": decision.authorized_treatment,
            "disposal_precautions": decision.disposal_precautions,
            "regulatory_reference": decision.regulatory_reference,
            "requires_confirmation": decision.requires_confirmation,
            "status_label": decision.status_label,
            "color": style["color"],
            "icon": style["icon"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to resolve ambiguity: {str(e)}")

# ==============================================================================
# 2. Digital Waste Records Registry (Layer 4)
# ==============================================================================
@app.get("/api/records")
def get_records(
    search: Optional[str] = None,
    category: Optional[str] = None,
    department: Optional[str] = None,
    status: Optional[str] = None
):
    """Retrieve filtered digital waste records from SQLite database"""
    conn = get_db()
    cursor = conn.cursor()
    query = "SELECT * FROM records WHERE 1=1"
    params = []

    if search:
        query += " AND (id LIKE ? OR predicted_category LIKE ? OR confirmed_category LIKE ? OR department LIKE ? OR operator LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term, term, term])
    if category:
        query += " AND (confirmed_category = ? OR confirmed_category LIKE ? OR predicted_category LIKE ?)"
        cat_term = f"%{category}%"
        params.extend([category, cat_term, cat_term])
    if department:
        query += " AND department = ?"
        params.append(department)
    if status:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY created_at DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    records = [dict(r) for r in rows]
    conn.close()
    return records

@app.post("/api/records")
def create_record(item: RecordCreate):
    """Step 6: Save confirmed waste record, assign collection task, and log audit history"""
    conn = get_db()
    cursor = conn.cursor()

    # Generate sequential Waste ID starting from 1 (MW-1, MW-2, MW-3, etc.)
    cursor.execute("SELECT id FROM records")
    all_rows = cursor.fetchall()
    max_num = 0
    for r in all_rows:
        rid = str(r["id"])
        if "-" in rid:
            part = rid.split("-")[-1]
            if part.isdigit():
                max_num = max(max_num, int(part))
        elif rid.isdigit():
            max_num = max(max_num, int(rid))
    next_num = max_num + 1
    new_id = f"MW-{next_num}"

    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%I:%M %p")
    
    pred_cat = item.predicted_category or item.category or item.confirmed_category or "General Waste"
    conf_cat = item.confirmed_category or item.category or pred_cat
    dept = item.department or "General Ward"
    qty = float(item.quantity if item.quantity is not None else 1.0)
    conf = float(item.confidence if item.confidence is not None else 95.0)
    op = item.operator or "Staff Operator"
    img = item.image_url or ""

    # Step 4: Autonomous routing threshold: >= 65% auto-assigns, < 65% requires review
    review_flag = 1 if conf < 65.0 else 0
    if review_flag:
        status = "Requires Review"
    else:
        status = "Auto-Sorted by AI" if "AI" in op else "Verified"

    cursor.execute("""
        INSERT INTO records (id, image_url, predicted_category, confirmed_category, confidence, department, quantity, operator, date, time, status, human_review_required)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        new_id, img, pred_cat, conf_cat,
        conf, dept, qty, op,
        date_str, time_str, status, review_flag
    ))

    # Step 7: Auto-assign Collection Task
    priority = "Urgent" if conf_cat in ["Sharps", "Infectious Waste"] else "Normal"
    deadline = "Within 1 hr" if priority == "Urgent" else "Within 3 hrs"
    cursor.execute("""
        INSERT INTO collections (record_id, department, category, quantity, operator, deadline, pickup_time, completion_time, status, priority)
        VALUES (?, ?, ?, ?, ?, ?, '—', '—', 'Pending', ?)
    """, (new_id, dept, conf_cat, qty, op, deadline, priority))

    # Log to Audit Trail
    audit_desc = f"Logged {conf_cat} ({qty} kg) in {dept}. Confirmed by {op}."
    if review_flag:
        audit_desc += " Flagged for human review (confidence < 80%)."
    cursor.execute("""
        INSERT INTO audit_logs (user_name, action, target_id, changes_made, result)
        VALUES (?, 'RECORD_CREATED', ?, ?, 'Success')
    """, (op, new_id, audit_desc))

    # If low confidence, log active alert
    if review_flag:
        cursor.execute("""
            INSERT INTO alerts (type, title, description, location, severity, status)
            VALUES (?, ?, ?, ?, 'Medium', 'Active')
        """, (
            "info",
            f"AI classification review flagged for {new_id}",
            f"Item predicted as {pred_cat} with {conf}% confidence requires human confirmation.",
            dept
        ))

    conn.commit()
    conn.close()
    return {"message": "Record saved successfully", "id": new_id, "status": status}

@app.put("/api/records/{record_id}")
def update_record(record_id: str, item: RecordUpdate):
    """Step 4: Human verification override / record update with audit log"""
    conn = get_db()
    cursor = conn.cursor()

    fields = []
    params = []
    changes = []
    if item.confirmed_category is not None:
        fields.append("confirmed_category = ?")
        params.append(item.confirmed_category)
        changes.append(f"category -> {item.confirmed_category}")
    if item.department is not None:
        fields.append("department = ?")
        params.append(item.department)
        changes.append(f"department -> {item.department}")
    if item.quantity is not None:
        fields.append("quantity = ?")
        params.append(item.quantity)
        changes.append(f"quantity -> {item.quantity}kg")
    if item.status is not None:
        fields.append("status = ?")
        params.append(item.status)
        changes.append(f"status -> {item.status}")

    if fields:
        params.append(record_id)
        cursor.execute(f"UPDATE records SET {', '.join(fields)} WHERE id = ?", params)
        cursor.execute("""
            INSERT INTO audit_logs (user_name, action, target_id, changes_made, result)
            VALUES (?, 'RECORD_UPDATED', ?, ?, 'Success')
        """, (item.operator or "Staff", record_id, ", ".join(changes)))
        conn.commit()

    conn.close()
    return {"message": f"Record {record_id} updated"}

@app.delete("/api/records/{record_id}")
def delete_record(record_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM records WHERE id = ?", (record_id,))
    cursor.execute("DELETE FROM collections WHERE record_id = ?", (record_id,))
    cursor.execute("""
        INSERT INTO audit_logs (user_name, action, target_id, changes_made, result)
        VALUES ('Administrator', 'RECORD_DELETED', ?, 'Record removed from digital registry', 'Success')
    """, (record_id,))
    conn.commit()
    conn.close()
    return {"message": f"Record {record_id} deleted"}

# ==============================================================================
# 3. Collection Management (Layer 4 & 5)
# ==============================================================================
@app.get("/api/collections")
def get_collections():
    """Retrieve collection tracking tasks"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM collections ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.put("/api/collections/{col_id}/status")
def update_collection_status(col_id: int, payload: CollectionStatusUpdate):
    """Step 8: Move collection task from Pending -> In Transit -> Collected"""
    conn = get_db()
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%I:%M %p")

    cursor.execute("SELECT record_id, department, category FROM collections WHERE id = ?", (col_id,))
    col = cursor.fetchone()
    if not col:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    if payload.status == "In Transit":
        cursor.execute("UPDATE collections SET status = 'In Transit', pickup_time = ? WHERE id = ?", (now_str, col_id))
    elif payload.status == "Collected":
        cursor.execute("UPDATE collections SET status = 'Collected', completion_time = ? WHERE id = ?", (now_str, col_id))
        cursor.execute("UPDATE records SET status = 'Collected' WHERE id = ?", (col["record_id"],))

    operator_name = payload.operator or "Sanitation Staff"
    cursor.execute("""
        INSERT INTO audit_logs (user_name, action, target_id, changes_made, result)
        VALUES (?, 'COLLECTION_STATUS_CHANGE', ?, ?, 'Success')
    """, (operator_name, f"COL-{col_id}", f"Status updated to {payload.status} at {now_str}"))

    conn.commit()
    conn.close()
    return {"message": f"Collection task #{col_id} updated to {payload.status}"}

# ==============================================================================
# 4. Hospital Locations, Alerts & Audit Logs (Layer 4 & 5)
# ==============================================================================
@app.get("/api/locations")
def get_locations():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM locations ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.get("/api/alerts")
def get_alerts():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alerts ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/api/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE alerts SET status = 'Resolved' WHERE id = ?", (alert_id,))
    cursor.execute("""
        INSERT INTO audit_logs (user_name, action, target_id, changes_made, result)
        VALUES ('Administrator', 'ALERT_RESOLVED', ?, 'Alert marked resolved by operator', 'Success')
    """, (f"ALERT-{alert_id}",))
    conn.commit()
    conn.close()
    return {"message": f"Alert {alert_id} resolved"}

@app.get("/api/audit-logs")
def get_audit_logs():
    """Retrieve complete regulatory audit trail"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 20")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ==============================================================================
# 5. Hospital Analytics & Dashboard (Layer 5)
# ==============================================================================
@app.get("/api/stats")
def get_stats():
    """Step 9: Real-time metrics, category distribution & departmental breakdown"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*), SUM(quantity), AVG(confidence) FROM records")
    total_count, total_weight, avg_confidence = cursor.fetchone()
    total_weight = round(float(total_weight or 0), 1)
    avg_confidence = round(float(avg_confidence or 94.0), 1)

    cursor.execute("SELECT COUNT(*) FROM collections WHERE status = 'Pending' OR status = 'In Transit'")
    pending_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM alerts WHERE status = 'Active'")
    active_alerts = cursor.fetchone()[0]

    # Category Breakdown
    cursor.execute("SELECT confirmed_category, COUNT(*), SUM(quantity) FROM records GROUP BY confirmed_category")
    cat_rows = cursor.fetchall()
    categories_data = [
        {"name": row[0], "count": row[1], "kg": round(float(row[2] or 0), 1)}
        for row in cat_rows
    ]

    # Department Breakdown
    cursor.execute("SELECT department, SUM(quantity) FROM records GROUP BY department")
    dept_rows = cursor.fetchall()
    departments_data = [
        {"department": r[0], "kg": round(float(r[1] or 0), 1)}
        for r in dept_rows
    ]

    conn.close()
    return {
        "total_records": total_count,
        "total_weight_kg": total_weight,
        "avg_confidence": avg_confidence,
        "pending_collections": pending_count,
        "active_alerts": active_alerts,
        "category_distribution": categories_data,
        "department_distribution": departments_data
    }

# ==============================================================================
# 6. Audit CSV Export (Layer 4 & 5)
# ==============================================================================
@app.get("/api/export-csv")
@app.get("/api/reports/export-csv")
def export_csv():
    """Step 10 Report: Generate official CSV audit export"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, predicted_category, confirmed_category, department, quantity, confidence, operator, date, time, status, human_review_required
        FROM records ORDER BY created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Waste ID", "AI Predicted Category", "Confirmed Category", "Department",
        "Quantity (kg)", "AI Confidence (%)", "Operator", "Date", "Time", "Status", "Human Review Flag"
    ])
    for r in rows:
        writer.writerow(list(r))
        
    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode("utf-8")),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=SmartMedWaste_Audit_Log.csv"}
    )

# ==============================================================================
# 7. Future Autonomous Robot Integration Interface (Section 7 Extension)
# ==============================================================================
@app.get("/api/robot-status")
def get_robot_status():
    """Returns AMR collector telemetry matching Autodesk Fusion CAD concept"""
    return robot_state

@app.post("/api/robot-dispatch")
def dispatch_robot(dispatch: RobotDispatch):
    """Simulates autonomous dispatch of AMR mobile unit to collect waste from ward"""
    robot_state["assigned_task"] = f"Collection task {dispatch.task_id} in {dispatch.department}"
    robot_state["navigation_state"] = f"En Route to {dispatch.department}"
    robot_state["last_ping"] = "Just now"

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO audit_logs (user_name, action, target_id, changes_made, result)
        VALUES ('AMR-AUTONOMOUS', 'ROBOT_DISPATCHED', ?, ?, 'En Route')
    """, (dispatch.task_id, f"Dispatched AMR-UNIT-01 to {dispatch.department}"))
    conn.commit()
    conn.close()

    return {"message": f"Autonomous Mobile Robot dispatched to {dispatch.department}", "robot": robot_state}

# ==============================================================================
# 8. Static Web Routes
# ==============================================================================
STATIC_DIR = os.path.dirname(__file__)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
SAMPLE_DIR = os.path.join(STATIC_DIR, "sample_images")
if os.path.exists(SAMPLE_DIR):
    app.mount("/sample_images", StaticFiles(directory=SAMPLE_DIR), name="sample_images")

@app.get("/")
def serve_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

@app.get("/style.css")
def serve_css():
    return FileResponse(os.path.join(STATIC_DIR, "style.css"))

@app.get("/script.js")
def serve_js():
    return FileResponse(os.path.join(STATIC_DIR, "script.js"))

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("  SmartMedWaste AI — Research Prototype Server Ready")
    print("  Open browser: http://127.0.0.1:8000")
    print("="*60 + "\n")
    uvicorn.run(app, host="127.0.0.1", port=8000)
