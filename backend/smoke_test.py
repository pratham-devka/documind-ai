"""End-to-end smoke test for DocuMind AI.

1. Start the backend:   uvicorn main:app
2. In a second terminal: python smoke_test.py

It uploads a tiny generated PDF, asks questions, checks the answers, then deletes the PDF.
"""
import sys

import httpx
import pymupdf

BASE = "http://127.0.0.1:8000"
FILENAME = "smoke_test_doc.pdf"
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(("PASS" if ok else "FAIL") + "  " + name + (f"  -> {detail}" if detail else ""))


def make_pdf():
    """Build a 2-page PDF about an invented place, so the LLM cannot know the facts already."""
    doc = pymupdf.open()
    page1 = doc.new_page()
    page1.insert_textbox(
        pymupdf.Rect(50, 50, 550, 300),
        "The Zephyria Orbital Station was completed in 2041. Its main purpose is to study solar wind.",
        fontsize=12,
    )
    page2 = doc.new_page()
    page2.insert_textbox(
        pymupdf.Rect(50, 50, 550, 300),
        "Crew: the Zephyria Orbital Station is staffed by exactly seven astronauts. "
        "The supply shuttle is named Albatross.",
        fontsize=12,
    )
    data = doc.tobytes()
    doc.close()
    return data


def main():
    try:
        client = httpx.Client(base_url=BASE, timeout=180)
        health = client.get("/health").json()
    except httpx.HTTPError:
        sys.exit("Cannot reach the backend. Start it first: uvicorn main:app")

    check("health", health.get("status") == "ok" and health.get("groq_api_key_set") and health.get("groq_model_set"), str(health))

    # Remove a leftover copy from an earlier failed run
    for d in client.get("/documents").json()["documents"]:
        if d["filename"] == FILENAME:
            client.delete(f"/documents/{d['document_id']}")

    pdf = make_pdf()
    r = client.post("/upload", files={"file": (FILENAME, pdf, "application/pdf")})
    ok = r.status_code == 200 and r.json().get("pages") == 2
    check("upload PDF", ok, r.text[:150])
    if not ok:
        sys.exit("Upload failed, so the remaining checks are skipped.")
    document_id = r.json()["document_id"]

    r = client.post("/upload", files={"file": (FILENAME, pdf, "application/pdf")})
    check("duplicate upload is rejected (409)", r.status_code == 409, str(r.status_code))

    r = client.post("/upload", files={"file": ("notes.txt", b"hello", "text/plain")})
    check("non-PDF is rejected (400)", r.status_code == 400, str(r.status_code))

    docs = client.get("/documents").json()["documents"]
    check("document is listed", any(d["document_id"] == document_id for d in docs))

    r = client.post("/chat", json={"question": "How many astronauts staff the Zephyria Orbital Station?"})
    if r.status_code == 200:
        data = r.json()
        answer = data["answer"].lower()
        pages = [s["page"] for s in data["sources"]]
        check("answer contains the right fact", "seven" in answer or "7" in answer, data["answer"][:120])
        check("sources include page 2", 2 in pages, f"pages={pages}")
    else:
        check("chat (factual question)", False, f"status {r.status_code}: {r.text[:150]}")

    r = client.post("/chat", json={"question": "Who won the football World Cup in 2018?"})
    if r.status_code == 200:
        data = r.json()
        check("out-of-scope question is refused", "could not find" in data["answer"].lower(), data["answer"][:120])
    else:
        check("chat (out-of-scope question)", False, f"status {r.status_code}: {r.text[:150]}")

    r = client.post("/chat", json={"question": ""})
    check("empty question is rejected (422)", r.status_code == 422, str(r.status_code))

    r = client.delete(f"/documents/{document_id}")
    check("delete document", r.status_code == 200, r.text[:100])
    r = client.delete(f"/documents/{document_id}")
    check("delete again gives 404", r.status_code == 404, str(r.status_code))

    passed = sum(results)
    print(f"\n{passed}/{len(results)} checks passed")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()