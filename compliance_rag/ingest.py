# ingest.py
import asyncio, os, uuid
from typing import List
from dotenv import load_dotenv

from semantic_kernel.connectors.qdrant import QdrantCollection
from .schema import compliance_definition
from qdrant_client.http.exceptions import UnexpectedResponse

load_dotenv()

def _id() -> str:
    return str(uuid.uuid4())

def _records() -> List[dict]:
    # One record can satisfy multiple frameworks; we’ll embed the concatenated text by
    # putting a STRING in 'embedding' (SK will compute the vector automatically).
    R = []

    R.append({
        "id": _id(),
        "control_id": "AC-001",
        "title": "MFA + Admin restriction + Central sign-in logging",
        "content": (
            "Enforce MFA; restrict admin privileges; unique IDs; role-based access; "
            "central sign-in logs (immutable 12 months) and alert on anomalous admin actions. "
            "Evidence: SIEM dashboard, policy, sample log export."
        ),
        "frameworks": [
            "ISO27001:A.5.15","ISO27001:A.8.15",
            "CDR:Schedule2:Req1","CDR:SecurityProfile",
            "APRA:CPS234:Controls/Testing/Incident",
            "ITGC:Access/Operations"
        ],
        "categories": ["access_control","logging","monitoring"],
        "evidence_type": "automated",
        "source_url": "https://www.cdr.gov.au/for-providers/it-requirements-data-recipients",
        # Auto-embed this string:
        "embedding": "MFA admin restriction sign-in logs SIEM immutable retention anomalies",
    })

    R.append({
        "id": _id(),
        "control_id": "IM-002",
        "title": "Identity lifecycle & access reviews",
        "content": (
            "Provision by role; periodic access reviews; prompt deprovision; "
            "service accounts owned & rotated; enforced password standards."
        ),
        "frameworks": ["ISO27001:A.5.16","CDR:Schedule2:Req1","APRA:CPS234:Roles/Controls","ITGC:Access"],
        "categories": ["access_control","iam"],
        "evidence_type": "manual",
        "source_url": "https://www.isms.online/iso-27001/annex-a/5-16-identity-management-2022/",
        "embedding": "identity lifecycle joiner mover leaver reviews deprovision service accounts rotation",
    })

    R.append({
        "id": _id(),
        "control_id": "PAM-003",
        "title": "Privileged Access Management (PAM) with session recording",
        "content": (
            "Break-glass workflow with approvals; PAM vault; session recording; no shared admin accounts; "
            "quarterly review of privileges."
        ),
        "frameworks": ["ISO27001:A.8.2","CDR:Schedule2:Req1","ITGC:Access"],
        "categories": ["access_control","privileged_access"],
        "evidence_type": "automated",
        "source_url": "https://www.isms.online/iso-27001/annex-a/8-2-use-of-privileged-access-rights-2022/",
        "embedding": "privileged access PAM vault session recording approvals break glass",
    })

    R.append({
        "id": _id(),
        "control_id": "CHG-004",
        "title": "Formal Change Management (SoD, approvals, testing)",
        "content": (
            "RFCs with risk assessment; segregation of duties; approvals; pre-prod testing; "
            "deployment logging; emergency change review."
        ),
        "frameworks": ["ISO27001:A.8.32","ITGC:Change","CDR:Schedule2:Req4"],
        "categories": ["change_management"],
        "evidence_type": "manual",
        "source_url": "https://www.isms.online/iso-27001/annex-a/8-32-change-management-2022/",
        "embedding": "change management SoD approvals testing deployment logging emergency review",
    })

    R.append({
        "id": _id(),
        "control_id": "BK-005",
        "title": "Backups with periodic restore testing (RPO/RTO)",
        "content": (
            "Daily encrypted backups; 30-day retention + monthly offsite; quarterly restore tests; "
            "RPO/RTO documented."
        ),
        "frameworks": ["ISO27001:A.8.13","APRA:CPS234:Availability","ITGC:Operations"],
        "categories": ["backup","dr"],
        "evidence_type": "automated",
        "source_url": "https://www.isms.online/iso-27001/annex-a/8-13-information-backup-2022/",
        "embedding": "backups encrypted retention restore tests RPO RTO offsite",
    })

    R.append({
        "id": _id(),
        "control_id": "INC-006",
        "title": "Incident Response & Regulator Notifications",
        "content": (
            "Documented triage/runbooks; 24x7 on-call; post-incident reviews; "
            "notify APRA within 72 hours for material incidents; CDR Service Management Portal coordination."
        ),
        "frameworks": ["ISO27001:A.5.24","APRA:CPS234:72h","CDR:Incidents"],
        "categories": ["incident_response"],
        "evidence_type": "manual",
        "source_url": "https://handbook.apra.gov.au/standard/cps-234",
        "embedding": "incident management APRA 72 hours notification post incident review",
    })

    return R

async def ingest_samples():
    definition = compliance_definition()
    async with QdrantCollection[str, dict](record_type=dict, definition=definition) as col:
        try:
            if os.getenv("RESET_INDEX") == "1":
                # use the underlying client to drop the collection
                client = col.qdrant_client
                await client.delete_collection(collection_name=definition.collection_name)
            await col.ensure_collection_exists()
        except UnexpectedResponse as e:
            # Ignore "already exists" conflicts from Qdrant
            if "already exists" not in str(e).lower() and "exists" not in str(e).lower():
                raise
        # Now upsert your records
        await col.upsert(_records())

if __name__ == "__main__":
    asyncio.run(ingest_samples())
