import os
from functools import wraps
from io import BytesIO
from flask import Flask, request, jsonify, send_file
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)
TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN", "")

def internal_only(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not TOKEN or request.headers.get("X-Internal-Token") != TOKEN:
            return jsonify({"error": "unauthorized"}), 401
        return fn(*args, **kwargs)
    return wrapper

@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "flask-proposals"})

@app.post("/internal/lead-notification")
@internal_only
def lead_notification():
    payload = request.get_json(silent=True) or {}
    required = ("lead_id", "name", "event_type", "city_state")
    if any(not payload.get(key) for key in required):
        return jsonify({"error": "invalid_payload"}), 400
    # Ponto de extensão: conectar e-mail/WhatsApp Business oficial ou fila.
    app.logger.info("Novo lead recebido: id=%s nome=%s", payload["lead_id"], payload["name"])
    return jsonify({"accepted": True, "lead_id": payload["lead_id"]}), 202

@app.post("/internal/proposal.pdf")
@internal_only
def proposal_pdf():
    data = request.get_json(silent=True) or {}
    if not data.get("client_name") or not data.get("event_name"):
        return jsonify({"error": "client_name e event_name são obrigatórios"}), 400
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setTitle("Proposta Dom Elvis Acústico Guitar")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(48, 790, "DOM ELVIS — ACÚSTICO GUITAR")
    pdf.setFont("Helvetica", 11)
    lines = [
        f"Proposta para: {data['client_name']}",
        f"Evento: {data['event_name']}",
        f"Data: {data.get('event_date', 'A definir')}",
        f"Local: {data.get('location', 'A definir')}",
        f"Formato: {data.get('format', 'A definir')}",
        f"Investimento: {data.get('price', 'Sob consulta')}",
        "",
        "Escopo e observações:",
        data.get("notes", "Condições e detalhes a alinhar com a produção."),
    ]
    y = 745
    for line in lines:
        for segment in [line[i:i+95] for i in range(0, len(line), 95)] or [""]:
            pdf.drawString(48, y, segment)
            y -= 20
    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return send_file(buffer, mimetype="application/pdf", as_attachment=True,
                     download_name="proposta-dom-elvis.pdf")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
