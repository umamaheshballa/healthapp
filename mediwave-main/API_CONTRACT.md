# MediWeave API Contract

## Overview
MediWeave provides a REST API for telehealth decision support. The API accepts patient symptom data and returns comprehensive analysis including triage, treatment recommendations, and safety validations.

## Base URL
```
http://localhost:8000
```

## Authentication
None required for this version.

## Endpoints

### POST /analyze

Analyzes patient symptoms and returns the complete pipeline output.

#### Request
- **Method**: POST
- **Content-Type**: application/json

**Request Body Schema:**
```json
{
  "age": "integer (required, 0-120)",
  "gender": "string (required) - 'male', 'female', or 'other'",
  "symptoms": "array of strings (required, 1-15 items) - list of symptom descriptions",
  "duration_days": "integer (required, 0-3650) - how long symptoms have lasted",
  "severity": "string (required) - 'low', 'medium', or 'high'",
  "existing_conditions": "array of strings (optional) - list of existing medical conditions",
  "medications": "array of strings (optional) - list of current medications",
  "allergies": "array of strings (optional) - list of known allergies",
  "language": "string (optional, default: 'en') - language code for responses",
  "raw_text": "string (optional) - raw text description of symptoms"
}
```

**Example Request:**
```json
{
  "age": 45,
  "gender": "male",
  "symptoms": ["chest pain", "shortness of breath", "fatigue"],
  "duration_days": 2,
  "severity": "medium",
  "existing_conditions": ["hypertension"],
  "medications": ["aspirin"],
  "allergies": [],
  "language": "en"
}
```

#### Response
- **Content-Type**: application/json

**Response Schema:**
Returns the complete `FinalResponseV2` object from the pipeline, including:
- `triage`: Triage information (risk level, confidence, normalized symptoms, reasoning)
- `treatments`: Treatment recommendations (allopathy, ayurveda, homeopathy)
- `safety`: Safety validation results
- `translated_output`: Final formatted response
- `language`: Response language
- `patterns`: Detected clinical patterns
- `uncertainty`: Uncertainty quantification
- `firewall`: Safety firewall results
- `fusion`: Decision fusion results
- `followup`: Follow-up questions
- `trace`: Pipeline execution trace

**Example Response:**
```json
{
  "triage": {
    "risk_level": "emergency",
    "confidence": 0.9,
    "status": "complete",
    "normalized": {
      "age": 45,
      "gender": 0,
      "symptom_vector": [0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0],
      "symptom_names": ["chest_pain", "shortness_of_breath", "fatigue"],
      "duration_days": 2,
      "severity": 1,
      "comorbidity_flag": 1,
      "medication_flag": 1,
      "language": "en"
    },
    "reasoning": {
      "features_detected": ["chest_pain", "fatigue", "shortness_of_breath"],
      "rules_triggered": ["R_EMERG_PATTERN"],
      "ensemble_score": 0.0,
      "uncertainty_score": 0.0,
      "data_completeness": 1.0,
      "triage_reasoning": ["Emergency symptom combination detected"],
      "safety_rules_triggered": [],
      "risk_domains": []
    }
  },
  "treatments": {
    "allopathy": {
      "primary_diagnosis": "Acute Coronary Syndrome",
      "treatments": ["Aspirin 325mg stat", "Nitroglycerin SL"],
      "urgency": "immediate"
    },
    "ayurveda": {
      "primary_diagnosis": "Hridroga",
      "treatments": ["Arjuna bark decoction", "Meditation"],
      "urgency": "supportive"
    },
    "homeopathy": {
      "primary_diagnosis": "Cactus Grandiflorus",
      "treatments": ["Cactus Grandiflorus 30C", "Crataegus 200C"],
      "urgency": "complementary"
    }
  },
  "safety": {
    "is_safe": true,
    "warnings": [],
    "conflicts": []
  },
  "translated_output": {
    "language": "en",
    "content": "EMERGENCY: Seek immediate medical attention..."
  },
  "language": "en",
  "patterns": ["cardiac_emergency"],
  "uncertainty": {
    "score": 0.1,
    "factors": ["symptom_clarity"]
  },
  "firewall": {
    "passed": true,
    "reasons": []
  },
  "fusion": {
    "method": "weighted_average",
    "confidence": 0.85
  },
  "followup": ["When did the chest pain start exactly?"],
  "trace": {
    "execution_time_ms": 150,
    "steps_completed": ["normalize", "triage", "patterns", "agents", "safety"]
  }
}
```

#### Error Responses

**400 Bad Request**
```json
{
  "detail": "Validation error details"
}
```

**500 Internal Server Error**
```json
{
  "detail": "Error description"
}
```

## Data Types

### RiskLevel
- `low`
- `moderate`
- `high`
- `urgent`

### Severity
- `mild`
- `moderate`
- `severe`

### Gender
- `male`
- `female`
- `other`

## Rate Limiting
None implemented.

## Versioning
API version is included in the response metadata. Current version: 1.0.0

## Testing
Use the provided `api_test.json` file for testing the endpoint.