from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from shared_schema import PatientInput
from pipeline import run_pipeline

app = FastAPI(
    title="MediWeave API",
    description="MediWeave Telehealth Decision Engine API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/analyze")
async def analyze_patient(patient: PatientInput):
    """
    Analyze patient symptoms and return pipeline output.
    """
    # Run the pipeline
    result = run_pipeline(patient)
    
    # Return the result as JSON
    return result.dict() if hasattr(result, 'dict') else result
