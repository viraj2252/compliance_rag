# app.py
import asyncio
from .ingest import ingest_samples
from .rag import answer

async def main():
    await ingest_samples()

    print("\nQ1 (APRA + ISO access control):\n")
    print(await answer(
        "Show one piece of evidence that satisfies access control for APRA CPS 234 and ISO 27001.",
        framework_filter=["APRA:CPS234:Controls/Testing/Incident", "ISO27001:A.5.15"]
    ))

    print("\nQ2 (ISO logging + CDR minimum controls):\n")
    print(await answer(
        "How do our sign-in logs meet both ISO 27001 logging and CDR minimum controls?",
        framework_filter=["ISO27001:A.8.15", "CDR:Schedule2:Req1"]
    ))

    print("\nQ3 (ITGC change mgmt evidence):\n")
    print(await answer(
        "Provide change management evidence suitable for financial audit ITGC and ISO 27001.",
        framework_filter=["ITGC:Change", "ISO27001:A.8.32"]
    ))

if __name__ == "__main__":
    asyncio.run(main())
