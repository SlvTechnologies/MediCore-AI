# MediCore AI — Clinical Decision Support Platform

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Claude_AI-Anthropic-8B5CF6?style=flat-square" />
  <img src="https://img.shields.io/badge/scikit--learn-1.5-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-15-336791?style=flat-square&logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/HIPAA-Aware-red?style=flat-square" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" />
</p>

> **AI-powered Clinical Decision Support Platform** for healthcare organizations — patient risk stratification, EHR summarization, ICD-10 coding, medication interaction checking, and audit logging. Powered by Claude AI.

---

## Overview

MediCore AI is an enterprise-grade clinical decision support system designed to assist healthcare providers with data-driven patient care decisions. It ingests clinical documentation, runs AI-powered analysis, scores patient risk, suggests ICD-10 diagnostic codes, checks for dangerous drug interactions, and generates physician-ready narratives — all through a secure, auditable REST API.

> **Disclaimer:** MediCore AI is a clinical decision *support* tool. It does not replace physician judgment. All AI-generated outputs must be reviewed and validated by qualified healthcare professionals before being used in clinical decisions.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     MediCore AI Platform                    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌───────────┐  │
│  │ Patients │  │ Clinical │  │   Risk   │  │Medications│  │
│  │   API    │  │ Records  │  │ Engine   │  │   API     │  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └─────┬─────┘  │
│       │              │             │               │        │
│  ┌────▼──────────────▼─────────────▼───────────────▼─────┐ │
│  │                  Service Layer                         │ │
│  │  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐  │ │
│  │  │ Risk Scoring│  │ Clinical AI  │  │  Medication  │  │ │
│  │  │   Service   │  │   Service    │  │   Service    │  │ │
│  │  └──────┬──────┘  └──────┬───────┘  └──────┬───────┘  │ │
│  └─────────┼────────────────┼─────────────────┼──────────┘ │
│            │                │                 │            │
│  ┌─────────▼────┐   ┌───────▼──────┐          │            │
│  │  scikit-learn│   │  Claude AI   │           │            │
│  │  Risk Models │   │  (Anthropic) │           │            │
│  └──────────────┘   └──────────────┘           │            │
│                                                │            │
│  ┌──────────────────────────────────────────────▼─────────┐ │
│  │              PostgreSQL Database + Audit Log           │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## Features

### 1. Patient Risk Stratification
Multi-factor weighted risk scoring engine evaluates patients across age, chronic conditions, active admissions, allergy burden, and high-risk diagnoses. Produces a 0–100 risk score with severity classification (LOW / MEDIUM / HIGH / CRITICAL) and actionable recommendations. Supports bulk stratification for entire patient populations.

### 2. AI Clinical Document Summarization
Clinical notes, admission records, lab results, and discharge summaries are automatically analyzed by Claude AI to extract key findings, generate concise clinical summaries, identify action items, and flag urgent risk signals — reducing documentation review time for busy clinicians.

### 3. ICD-10 Code Extraction
Automatic extraction of ICD-10 diagnostic codes from clinical text using pattern matching and NLP. Supports 50+ common diagnostic categories including cardiovascular, metabolic, respiratory, neurological, and infectious disease conditions.

### 4. Medication Interaction Checking
Rule-based drug interaction database checks medication combinations against known interaction pairs, flagging severity levels (CRITICAL, HIGH, MEDIUM). Also checks prescribed medications against a patient's known chronic conditions for contraindication warnings.

### 5. AI Risk Narrative Generation
Claude AI generates physician-readable clinical narratives for high-risk patients — suitable for handoff notes, care team briefings, or rapid response escalation documentation.

### 6. Role-Based Access Control
JWT-authenticated endpoints with RBAC roles: PHYSICIAN, NURSE, ADMIN, VIEWER. Sensitive operations (bulk stratification, risk reporting) require elevated permissions.

### 7. HIPAA-Aware Audit Logging
Every patient record access, modification, and risk assessment is logged to an immutable audit trail with entity type, action, performing user, timestamp, and IP address — supporting compliance and investigation workflows.

### 8. Batch Patient Processing
Bulk risk stratification across entire patient populations, with results sorted by risk score for efficient clinical triage prioritization.

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/v1/auth/register` | Public | Register new user |
| POST | `/api/v1/auth/login` | Public | Login, receive JWT |
| POST | `/api/v1/patients` | Required | Create patient record |
| GET | `/api/v1/patients` | Required | List patients (search, paginate) |
| GET | `/api/v1/patients/{id}` | Required | Get patient details |
| PATCH | `/api/v1/patients/{id}` | Required | Update patient record |
| POST | `/api/v1/clinical/records` | Required | Add clinical record + AI summarization |
| GET | `/api/v1/clinical/records/{patient_id}` | Required | Get patient clinical history |
| POST | `/api/v1/risk/assess/{patient_id}` | Required | Run risk assessment |
| GET | `/api/v1/risk/stratify` | Required | Stratify all active patients |
| POST | `/api/v1/medications/check-interactions` | Required | Drug interaction check |
| GET | `/api/v1/medications/patient/{patient_id}` | Required | Patient medications |
| GET | `/health` | Public | Service health check |

---

## Data Model

```
Patient
├── id (UUID)
├── mrn (Medical Record Number)
├── demographics (name, DOB, gender, blood type)
├── allergies (JSON array)
├── chronic_conditions (JSON array)
├── insurance_provider
└── admission/discharge dates

ClinicalRecord
├── patient_id → Patient
├── record_type (ADMISSION/DISCHARGE/PROGRESS_NOTE/LAB_RESULT/IMAGING)
├── raw_text
├── ai_summary (Claude AI generated)
├── icd10_codes (JSON array)
└── risk_score + risk_level

Medication
├── patient_id → Patient
├── drug_name, dosage, frequency
├── prescribing_physician
└── interaction_flags (JSON)

AuditLog
├── entity_type + entity_id
├── action performed
├── performed_by
├── timestamp + ip_address
└── old_value / new_value (change tracking)
```

---

## Risk Scoring Methodology

The risk engine uses a weighted additive model:

| Factor | Weight | Condition |
|--------|--------|-----------|
| Age ≥ 65 | +20 pts | Patient is 65–79 years old |
| Age ≥ 80 | +35 pts | Patient is 80+ years old |
| Chronic conditions | +10 pts each | Per condition, capped at +30 |
| High-risk diagnoses | +25 pts | Heart failure, cancer, sepsis, stroke, etc. |
| Multiple allergies (≥3) | +10 pts | Three or more documented allergies |
| Currently admitted | +15 pts | Active inpatient admission |

**Risk Levels:** LOW (0–34) · MEDIUM (35–59) · HIGH (60–79) · CRITICAL (80–100)

---

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Anthropic API key (optional — platform works without it, AI features are disabled)

### Quick Start

```bash
git clone https://github.com/SlvTechnologies/MediCore-AI.git
cd MediCore-AI

# Configure environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# Start all services
docker-compose up -d

# API available at:
# http://localhost:8000
# http://localhost:8000/docs  (Swagger UI)
```

### Local Development

```bash
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

export DATABASE_URL="postgresql+asyncpg://medicore:medicore123@localhost:5432/medicore"
export ANTHROPIC_API_KEY="your-key-here"

# Start PostgreSQL
docker-compose up -d db

uvicorn app.main:app --reload --port 8000
```

### Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

---

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://...` | PostgreSQL connection string |
| `SECRET_KEY` | (required) | JWT signing secret |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token expiry (24 hours) |
| `ANTHROPIC_API_KEY` | (optional) | Enable Claude AI features |

---

## Security Considerations

- All endpoints require JWT authentication except `/health` and `/auth/*`
- Passwords are hashed with bcrypt
- Audit logs capture all record access and modifications
- No PHI is logged to application logs — only audit trail records
- For production: use HTTPS, rotate `SECRET_KEY`, configure database SSL, enable field-level encryption for sensitive PHI

---

## License

MIT License — see [LICENSE](LICENSE) for details.

**SLV Technologies** · Enterprise Healthcare Technology
