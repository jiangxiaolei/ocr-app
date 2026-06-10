from dotenv import load_dotenv
load_dotenv()  # 必须在导入 ocr_service 之前加载

import os
import json
import uuid
import logging
from flask import (
    Flask,
    request,
    jsonify,
    send_from_directory,
    send_file,
    render_template,
)
from werkzeug.utils import secure_filename

from config import FIELD_KEYS, FIELD_LABELS
from ocr_service import recognize_image

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

RESULTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")

logging.basicConfig(level=logging.INFO)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def load_results():
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_results(results):
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/fields")
def get_fields():
    return jsonify({"fields": [{"key": k, "label": l} for k, l in zip(FIELD_KEYS, FIELD_LABELS)]})


@app.route("/api/upload", methods=["POST"])
def upload():
    files = request.files.getlist("files")
    if not files:
        return jsonify({"error": "请选择文件"}), 400

    uploaded = []
    for f in files:
        if f.filename == "":
            continue
        if not allowed_file(f.filename):
            return jsonify({"error": f"不支持的文件格式: {f.filename}，仅支持 jpg/jpeg/png"}), 400

        f.seek(0, os.SEEK_END)
        if f.tell() > MAX_FILE_SIZE:
            return jsonify({"error": f"文件过大: {f.filename}，单张不超过 10MB"}), 400
        f.seek(0)

        ext = f.filename.rsplit(".", 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        f.save(filepath)
        uploaded.append({"id": filename, "original_name": f.filename})

    return jsonify({"files": uploaded})


@app.route("/api/uploads/<filename>")
def serve_upload(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/api/recognize", methods=["POST"])
def recognize():
    file_ids = request.json.get("file_ids", [])
    if not file_ids:
        return jsonify({"error": "请指定要识别的文件"}), 400

    results = load_results()

    for fid in file_ids:
        filepath = os.path.join(UPLOAD_FOLDER, fid)
        if not os.path.exists(filepath):
            continue

        ocr_result = recognize_image(filepath)
        ocr_result["_file_id"] = fid
        results.append(ocr_result)

    save_results(results)
    return jsonify({"results": results, "total": len(results)})


@app.route("/api/results", methods=["GET"])
def get_results():
    return jsonify({"results": load_results()})


@app.route("/api/results", methods=["PUT"])
def update_results():
    data = request.json.get("results", [])
    save_results(data)
    return jsonify({"status": "ok"})


@app.route("/api/results", methods=["DELETE"])
def clear_results():
    save_results([])
    return jsonify({"status": "ok"})


@app.route("/api/export", methods=["GET"])
def export_excel():
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

    results = load_results()
    wb = Workbook()
    ws = wb.active
    ws.title = "踏勘表识别结果"

    # 表头样式
    header_font = Font(name="Arial", bold=True, size=11, color="FFFFFF")
    header_fill = PatternFill(start_color="1a73e8", end_color="1a73e8", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell_alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # 写表头
    for col_idx, label in enumerate(FIELD_LABELS, 1):
        cell = ws.cell(row=1, column=col_idx, value=label)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # 写数据行
    for row_idx, record in enumerate(results, 2):
        for col_idx, key in enumerate(FIELD_KEYS, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=record.get(key, ""))
            cell.alignment = cell_alignment
            cell.border = thin_border

    # 设置列宽
    for col_idx in range(1, len(FIELD_LABELS) + 1):
        ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = 18

    # 冻结首行
    ws.freeze_panes = "A2"

    export_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export.xlsx")
    wb.save(export_path)
    return send_file(export_path, as_attachment=True, download_name="踏勘表识别结果.xlsx")


if __name__ == "__main__":
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        print("⚠️  未设置 DASHSCOPE_API_KEY 环境变量，请创建 .env 文件并配置 API Key")
    else:
        print("✅ 已加载 API Key，模型:", os.getenv("DASHSCOPE_MODEL", "qwen3-vl-plus"))
    app.run(debug=True, host="0.0.0.0", port=8080)
