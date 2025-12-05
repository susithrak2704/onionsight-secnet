from flask import Flask, render_template, jsonify, send_file
import json
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO

app = Flask(__name__)

RESULTS_FILE = "../../results/results.json"  # adjust if necessary

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/results")
def results_json():
    try:
        with open(RESULTS_FILE, "r") as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/download-report")
def download_report():
    # Create PDF in-memory
    try:
        with open(RESULTS_FILE, "r") as f:
            results = json.load(f)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, height - 50, "OnionSight - Forensic Correlation Report")

    c.setFont("Helvetica", 10)
    y = height - 80
    # If results is a list or single object, handle accordingly
    items = results if isinstance(results, list) else [results]
    for i, item in enumerate(items, start=1):
        if y < 120:
            c.showPage()
            y = height - 50
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, f"Result {i}")
        y -= 18
        egress_ip = item.get("egress_ip", item.get("egress", "N/A"))
        egress_time = item.get("egress_time", item.get("time", "N/A"))
        packet_size = item.get("packet_size", item.get("size", "N/A"))
        c.setFont("Helvetica", 10)
        c.drawString(50, y, f"Egress IP: {egress_ip}   Time: {egress_time}   Packet Size: {packet_size}")
        y -= 16

        candidates = item.get("top_candidates", item.get("top_candidates", []))
        for cand in candidates:
            if y < 80:
                c.showPage()
                y = height - 50
            ingress = cand.get("ingress_ip", cand.get("ingress", "N/A"))
            score = cand.get("final_score", cand.get("final", cand.get("score", "N/A")))
            c.drawString(60, y, f"- Ingress: {ingress}    Score: {score}")
            y -= 14
        y -= 8

    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="onionsight_report.pdf", mimetype="application/pdf")

if __name__ == "__main__":
    app.run(debug=True)

