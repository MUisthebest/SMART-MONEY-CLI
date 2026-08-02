"""
AI extraction and classification tools — smartMoney_AI microservice (a separate
FastAPI app, default http://localhost:8000, override with AI_BASE_URL). No auth
token — these calls are independent of the Spring Boot backend's JWT.
"""

from ..core import mcp, run_ai, ai


@mcp.tool()
async def read_receipt_image(file_path: str) -> dict:
    """
    OCR a local receipt/bill image file into raw text.
    file_path: absolute path to a local image file (jpg/png/webp/...).
    Returns {"text": str}. This is text-only — no amount/category/type. Follow up
    with classify_spending_text(text) to get a category, then read the amount
    yourself from the text before calling create_transaction.
    """
    def _do():
        result = ai().process_file(file_path, "image")
        if not result.get("success"):
            return {"success": False, "error": result.get("error") or "OCR failed"}
        data = result.get("data") or {}
        if data.get("error"):
            return {"success": False, "error": data["error"]}
        return {"success": True, "text": data.get("text", "")}
    return await run_ai(_do)


@mcp.tool()
async def transcribe_voice_note(file_path: str) -> dict:
    """
    Transcribe a local voice memo/audio file into raw text.
    file_path: absolute path to a local audio file (wav/mp3/m4a/...).
    Returns {"text": str}. This is transcription-only — no amount/category/type.
    Follow up with classify_spending_text(text) to get a category, then read the
    amount yourself from the text before calling create_transaction.
    """
    def _do():
        result = ai().process_file(file_path, "voice")
        if not result.get("success"):
            return {"success": False, "error": result.get("error") or "Transcription failed"}
        data = result.get("data") or {}
        if data.get("error"):
            return {"success": False, "error": data["error"]}
        return {"success": True, "text": data.get("text", "")}
    return await run_ai(_do)


@mcp.tool()
async def classify_spending_text(text: str) -> dict:
    """
    Classify a free-form spending description into one of the 9 SmartMoney
    categories (FOOD, CLOTHING, UTILITIES, TRANSPORTATION, ENTERTAINMENT, HEALTH,
    SHOPPING, EDUCATION, OTHER).
    text: the transaction description — e.g. OCR/transcription output from
    read_receipt_image / transcribe_voice_note, or anything the user typed.
    Returns {"category": str, "confidence": float (0..1)}.
    """
    def _do():
        result = ai().classify_text(text)
        if not result.get("success"):
            return {"success": False, "error": result.get("error") or "Classification failed"}
        data = result.get("data") or {}
        return {"success": True, "category": data.get("category"), "confidence": data.get("confidence")}
    return await run_ai(_do)


@mcp.tool()
async def extract_transaction_from_file(file_path: str, input_type: str) -> dict:
    """
    Convenience combo: OCR/transcribe a local receipt image or voice note, then
    classify the extracted text into a spending category in one call.
    file_path: absolute path to a local file.
    input_type: "image" or "voice".
    Returns {"text": str, "category": str, "confidence": float}. Category is
    omitted if the extracted text was empty. You still need to read the amount
    out of "text" yourself (and pick INCOME vs EXPENSE) before calling
    create_transaction — this tool never guesses a number.
    """
    def _do():
        norm = (input_type or "").strip().lower()
        if norm not in ("image", "voice"):
            return {"success": False, "error": "input_type must be 'image' or 'voice'"}

        client = ai()
        extraction = client.process_file(file_path, norm)
        if not extraction.get("success"):
            return {"success": False, "error": extraction.get("error") or "Extraction failed"}
        extraction_data = extraction.get("data") or {}
        if extraction_data.get("error"):
            return {"success": False, "error": extraction_data["error"]}

        text = extraction_data.get("text", "")
        if not text.strip():
            return {"success": True, "text": text, "category": None, "confidence": None}

        classification = client.classify_text(text)
        if not classification.get("success"):
            # Extraction succeeded even though classification failed — still useful.
            return {
                "success": True, "text": text, "category": None, "confidence": None,
                "classification_error": classification.get("error"),
            }
        class_data = classification.get("data") or {}
        return {
            "success": True,
            "text": text,
            "category": class_data.get("category"),
            "confidence": class_data.get("confidence"),
        }
    return await run_ai(_do)
