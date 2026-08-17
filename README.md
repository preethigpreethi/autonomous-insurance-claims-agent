# Autonomous Insurance Claims Processing Agent

A lightweight Python implementation of the Synapx assessment brief.

## What it does

The agent processes FNOL (First Notice of Loss) documents and:

1. Extracts key policy, incident, claimant, asset and claim fields.
2. Identifies missing mandatory fields.
3. Classifies and routes the claim.
4. Produces a short explanation for the routing decision.
5. Returns the required JSON structure.

## Assessment rules implemented

- Estimated damage < 25,000 -> `Fast-track`
- Any mandatory field missing -> `Manual review`
- Incident description contains `fraud`, `inconsistent`, or `staged` -> `Investigation Flag`
- Claim type = injury -> `Specialist Queue`

The implementation checks investigation keywords first because they represent a higher-risk condition.

## Project structure

```text
insurance_claims_agent/
├── main.py
├── requirements.txt
├── README.md
├── sample_documents/
│   ├── claim_fast_track.txt
│   ├── claim_manual_review.txt
│   ├── claim_investigation.txt
│   └── claim_specialist.txt
├── outputs/
│   ├── claim_fast_track_result.json
│   ├── claim_manual_review_result.json
│   ├── claim_investigation_result.json
│   └── claim_specialist_result.json
└── tests/
    └── test_main.py
```

## Approach

The project uses `pypdf` for PDF text extraction and regular-expression/label matching for lightweight field extraction. This keeps the implementation easy to run and easy to explain.

The parser supports both PDF and TXT inputs. The label aliases include common ACORD-style wording such as `Name of Insured`, `Location of Loss`, `Description of Accident`, `Date of Loss and Time`, and `Estimate Amount`.

The included TXT files are synthetic FNOL examples created for demonstration/testing. No real customer data is used.

## Setup

Python 3.10+ is recommended.

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
python main.py sample_documents/claim_fast_track.txt
```

The JSON is printed in the terminal and saved to `outputs/`.

Try all examples:

```bash
python main.py sample_documents/claim_fast_track.txt
python main.py sample_documents/claim_manual_review.txt
python main.py sample_documents/claim_investigation.txt
python main.py sample_documents/claim_specialist.txt
```

## Test

```bash
python -m unittest discover -s tests -v
```

## Expected demonstration routes

| Sample | Expected route | Why |
|---|---|---|
| claim_fast_track | Fast-track | Complete mandatory data and damage below 25,000 |
| claim_manual_review | Manual review | Mandatory field is missing |
| claim_investigation | Investigation Flag | Description contains `staged` |
| claim_specialist | Specialist Queue | Claim type is injury |

## Example output

```json
{
  "extractedFields": {
    "policy_number": "POL-2026-00123",
    "policyholder_name": "Aarav Sharma",
    "effective_dates": "01-Jan-2026 to 31-Dec-2026",
    "incident_date": "12-Aug-2026",
    "incident_time": "14:30",
    "incident_location": "Bengaluru, Karnataka",
    "incident_description": "Rear-end collision at a traffic signal.",
    "claimant": "Aarav Sharma",
    "third_parties": "None",
    "contact_details": "9000000001",
    "asset_type": "Vehicle",
    "asset_id": "KA01AB1234",
    "estimated_damage": 12000.0,
    "claim_type": "Vehicle Damage",
    "attachments": "Accident photos, repair estimate",
    "initial_estimate": 11500.0
  },
  "missingFields": [],
  "recommendedRoute": "Fast-track",
  "reasoning": "Estimated damage is below 25,000."
}
```

## Notes for real FNOL PDFs

The assessment allows PDF/TXT FNOL documents. The included parser can read text-based PDFs. If a PDF is scanned as an image rather than containing selectable text, OCR would need to be added.

The provided ACORD Automobile Loss Notice is a useful form reference because it contains fields such as insured name, location of loss, description of accident, vehicle information, policy number, date of loss, and estimate amount. The project includes aliases for several of these labels.

## Submission

Push this folder to a GitHub repository and submit the repository URL to HR.

Do not upload private credentials, API keys, passwords, or real customer information.
