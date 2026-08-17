import json
import re
import sys
from pathlib import Path

from pypdf import PdfReader


MANDATORY_FIELDS = [
    "policy_number",
    "policyholder_name",
    "effective_dates",
    "incident_date",
    "incident_time",
    "incident_location",
    "incident_description",
    "claimant",
    "contact_details",
    "asset_type",
    "asset_id",
    "estimated_damage",
    "claim_type",
    "attachments",
    "initial_estimate",
]

INVESTIGATION_KEYWORDS = ("fraud", "inconsistent", "staged")


def read_document(file_path: Path) -> str:
    if file_path.suffix.lower() == ".pdf":
        reader = PdfReader(str(file_path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return file_path.read_text(encoding="utf-8", errors="ignore")


def clean(value):
    if value is None:
        return None
    value = re.sub(r"\s+", " ", value).strip(" :-\t")
    return value or None


def find_value(text: str, labels):
    labels_pattern = "|".join(re.escape(label) for label in labels)
    pattern = rf"(?:{labels_pattern})\s*(?:\:|-)\s*(.+)"
    match = re.search(pattern, text, flags=re.IGNORECASE)
    return clean(match.group(1)) if match else None


def find_money(text: str, labels):
    value = find_value(text, labels)
    if not value:
        return None
    match = re.search(r"[\d,]+(?:\.\d+)?", value)
    return float(match.group(0).replace(",", "")) if match else None


def extract_fields(text: str) -> dict:
    return {
        "policy_number": find_value(text, ["Policy Number", "Policy No", "Policy #"]),
        "policyholder_name": find_value(
            text, ["Policyholder Name", "Policy Holder", "Name of Insured"]
        ),
        "effective_dates": find_value(
            text, ["Effective Dates", "Policy Effective Dates", "Coverage Dates"]
        ),
        "incident_date": find_value(
            text, ["Incident Date", "Date of Incident", "Loss Date", "Date of Loss"]
        ),
        "incident_time": find_value(
            text, ["Incident Time", "Time of Incident", "Loss Time", "Date of Loss and Time"]
        ),
        "incident_location": find_value(
            text, ["Incident Location", "Location of Incident", "Location of Loss"]
        ),
        "incident_description": find_value(
            text, ["Incident Description", "Description of Accident", "Loss Description"]
        ),
        "claimant": find_value(text, ["Claimant", "Claimant Name"]),
        "third_parties": find_value(text, ["Third Parties", "Third Party"]),
        "contact_details": find_value(
            text, ["Contact Details", "Contact", "Phone", "Primary Phone"]
        ),
        "asset_type": find_value(text, ["Asset Type", "Vehicle Type", "Property Type", "Type"]),
        "asset_id": find_value(
            text, ["Asset ID", "Vehicle ID", "VIN", "V.I.N.", "Vehicle Number"]
        ),
        "estimated_damage": find_money(
            text, ["Estimated Damage", "Estimated Damage Amount", "Damage Estimate", "Estimate Amount"]
        ),
        "claim_type": find_value(text, ["Claim Type", "Type of Claim"]),
        "attachments": find_value(
            text, ["Attachments", "Attached Documents", "Documents Attached"]
        ),
        "initial_estimate": find_money(
            text, ["Initial Estimate", "Initial Damage Estimate", "Estimate Amount"]
        ),
    }


def route_claim(fields: dict):
    missing = [
        field for field in MANDATORY_FIELDS
        if fields.get(field) is None
    ]

    description = (fields.get("incident_description") or "").lower()
    claim_type = (fields.get("claim_type") or "").lower()
    damage = fields.get("estimated_damage")

    # Risk-first ordering: investigation takes precedence over other routing rules.
    if any(word in description for word in INVESTIGATION_KEYWORDS):
        return missing, "Investigation Flag", (
            "The incident description contains a potential investigation keyword."
        )

    if missing:
        return missing, "Manual review", (
            "One or more mandatory fields are missing: " + ", ".join(missing) + "."
        )

    if "injury" in claim_type:
        return missing, "Specialist Queue", "The claim type is injury."

    if damage is not None and damage < 25000:
        return missing, "Fast-track", "Estimated damage is below 25,000."

    return missing, "Manual review", (
        "No fast-track, specialist, or investigation rule applies."
    )


def process_claim(file_path: Path) -> dict:
    text = read_document(file_path)
    fields = extract_fields(text)
    missing, route, reasoning = route_claim(fields)

    return {
        "extractedFields": fields,
        "missingFields": missing,
        "recommendedRoute": route,
        "reasoning": reasoning,
    }


def main():
    if len(sys.argv) != 2:
        print("Usage: python main.py <path-to-pdf-or-txt>")
        sys.exit(1)

    file_path = Path(sys.argv[1])
    if not file_path.exists():
        print(f"File not found: {file_path}")
        sys.exit(1)

    result = process_claim(file_path)

    print(json.dumps(result, indent=2, ensure_ascii=False))

    output_path = Path("outputs") / f"{file_path.stem}_result.json"
    output_path.parent.mkdir(exist_ok=True)
    output_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"\nResult saved to: {output_path}")


if __name__ == "__main__":
    main()
