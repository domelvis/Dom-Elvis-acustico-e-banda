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


@app.get("/")
def api_index():
    return jsonify({
        "service": "flask-proposals",
        "endpoints": [
            {"method": "GET", "path": "/health", "auth": False},
            {"method": "POST", "path": "/internal/lead-notification", "auth": True},
            {"method": "POST", "path": "/internal/quote-summary", "auth": True},
            {"method": "POST", "path": "/internal/proposal.pdf", "auth": True},
        ],
    })


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "flask-proposals"})

@app.post("/internal/lead-notification")
@internal_only
def lead_notification():
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict):
        return jsonify({"error": "invalid_payload"}), 400
    lead_id = payload.get("lead_id")
    required_text = ("name", "event_type", "city_state")
    if (
        not isinstance(lead_id, int)
        or isinstance(lead_id, bool)
        or lead_id < 1
        or any(
            not isinstance(payload.get(key), str) or not payload[key].strip()
            for key in required_text
        )
    ):
        return jsonify({"error": "invalid_payload"}), 400
    app.logger.info("Novo lead recebido para processamento: id=%s", lead_id)
    return jsonify({"accepted": True, "lead_id": lead_id}), 202


@app.post("/internal/quote-summary")
@internal_only
def quote_summary():
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict):
        return jsonify({"error": "invalid_payload"}), 400
    client_name = payload.get("client_name")
    event_name = payload.get("event_name")
    if not isinstance(client_name, str) or not client_name.strip():
        return jsonify({"error": "client_name é obrigatório"}), 400
    if not isinstance(event_name, str) or not event_name.strip():
        return jsonify({"error": "event_name é obrigatório"}), 400
    lines = [
        f"Solicitante: {client_name.strip()}",
        f"Evento: {event_name.strip()}",
        f"Data: {payload.get('event_date') or 'A definir'}",
        f"Local: {payload.get('location') or 'A definir'}",
        f"Formato: {payload.get('format') or 'A definir'}",
        f"Público estimado: {payload.get('audience_estimate') or 'A definir'}",
        f"Investimento: {payload.get('price') or 'Sob consulta'}",
    ]
    if payload.get("notes"):
        lines.extend(["", "Observações:", str(payload["notes"])])
    return jsonify({"summary": "\n".join(lines)})

@app.post("/internal/proposal.pdf")
@internal_only
def proposal_pdf():
    data = request.get_json(silent=True) or {}
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("client_name"), str)
        or not data["client_name"].strip()
        or not isinstance(data.get("event_name"), str)
        or not data["event_name"].strip()
    ):
        return jsonify({"error": "client_name e event_name são obrigatórios"}), 400
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setTitle("Proposta Dom Elvis Acústico Guitar")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(48, 790, "DOM ELVIS — ACÚSTICO GUITAR")
    pdf.setFont("Helvetica", 11)
    lines = [
        f"Proposta para: {data['client_name'].strip()}",
        f"Evento: {data['event_name'].strip()}",
        f"Data: {str(data.get('event_date') or 'A definir')}",
        f"Local: {str(data.get('location') or 'A definir')}",
        f"Formato: {str(data.get('format') or 'A definir')}",
        f"Investimento: {str(data.get('price') or 'Sob consulta')}",
        "",
        "Escopo e observações:",
        str(data.get("notes") or "Condições e detalhes a alinhar com a produção."),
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
