# 🎯 Smart Ticket Router API | خدمة توجيه تذاكر العملاء (FastAPI + Arabic NLP)

A lightweight, modular **FastAPI** microservice for Arabic customer support ticket routing, priority escalation, and safety guardrails. Built with a clean separation between offline training (`train_model.py`), inference/guardrails (`router_engine.py`), and REST API serving (`app.py`).

## 📸 Screenshots
![Dashboard & Inference](demo_ticket_1.png)
![FastAPI Swagger Documentation](demo_ticket_2.png)

## ⚙️ Architecture & Engineering Highlights
- **Modular Inference Pipeline:** Decoupled training pipeline (`joblib` serialization) from API serving so the baseline `TF-IDF + LogisticRegression` classifier can be seamlessly swapped with a fine-tuned Arabic Transformer (e.g., `MARBERTv2`).
- **Arabic Text Normalization:** Custom preprocessing for diacritics removal and character normalization (`أ/إ/آ`, `ة/ه`, `ى/ي`).
- **Production Guardrails:**
  - Pre-inference **Abuse & Escalation Filter** to catch hostile messages immediately.
  - Post-inference **Confidence Thresholding (`45%`)** to route uncertain/out-of-domain messages to human triage instead of returning false classifications.
- **REST API & Auto-Docs:** Validated JSON endpoints (`POST /api/analyze`, `GET /api/metrics`) with interactive Swagger UI (`/docs`) and an integrated dark RTL testing dashboard.


👨‍💻 Developer
Hamed Al-Otheeb (حميد العذيب) — AI & Backend Engineering
