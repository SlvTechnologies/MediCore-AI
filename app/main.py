from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.routers import patients, clinical, risk, medications, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="MediCore AI — Clinical Decision Support Platform",
    description=(
        "AI-powered clinical decision support for healthcare organizations. "
        "Patient risk stratification, EHR summarization, ICD-10 code suggestions, "
        "medication interaction checking, and audit logging — powered by Claude AI."
    ),
    version="1.0.0",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Authentication", "description": "User registration and login"},
        {"name": "Patients", "description": "Patient management and medical records"},
        {"name": "Clinical Records", "description": "Clinical documentation with AI summarization"},
        {"name": "Risk Assessment", "description": "Patient risk scoring and stratification"},
        {"name": "Medications", "description": "Medication management and interaction checking"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(clinical.router)
app.include_router(risk.router)
app.include_router(medications.router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "service": "MediCore AI", "version": "1.0.0"}
