"""Local candidate-document library. No network calls."""
import base64
import binascii
import hashlib
import io
import os
import sqlite3
import zipfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

MAX_FILE = 5 * 1024 * 1024
MAX_FILES = 10
MAX_BODY = (MAX_FILE * 4 // 3 + 1024) * MAX_FILES + 4096
MAX_TEXT = 250_000
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TYPES = {".pdf": "application/pdf", ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}

@contextmanager
def database():
    path = Path(os.environ.get("EVIDENCEMATCH_DB", Path(__file__).with_name("data") / "candidates.sqlite3"))
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not path.exists():
        fd = os.open(path, os.O_CREAT | os.O_WRONLY, 0o600)
        os.close(fd)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS cv (
            id INTEGER PRIMARY KEY AUTOINCREMENT, sha TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL, ext TEXT NOT NULL, original BLOB NOT NULL,
            extracted TEXT NOT NULL, status TEXT NOT NULL, note TEXT NOT NULL,
            created TEXT NOT NULL)""")
            yield conn
    finally:
        conn.close()

def extract(ext, raw):
    """Return text plus status. No OCR in this release."""
    if ext == ".docx":
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            part = z.getinfo("word/document.xml")
            if part.file_size > 8 * 1024 * 1024:
                return "", "review", "Document expands beyond the text extraction limit."
            payload = z.read(part)
            if b"<!DOCTYPE" in payload.upper() or b"<!ENTITY" in payload.upper():
                return "", "review", "Unsupported Word document structure."
            root = ET.fromstring(payload)
            rows = ["".join((x.text or "") for x in p.iter(WORD_NS + "t")) for p in root.iter(WORD_NS + "p")]
            s = "\n".join(rows).strip()
    else:
        from pypdf import PdfReader
        pdf = PdfReader(io.BytesIO(raw), strict=False)
        if pdf.is_encrypted:
            return "", "review", "Password-protected PDF. Import an unlocked copy."
        if len(pdf.pages)>100:
            return "", "review", "PDF exceeds the 100-page extraction limit."
        pages = [(p.extract_text() or "").strip() for p in pdf.pages]
        s = "\n\n".join(p for p in pages if p)
        if s and any(not p for p in pages):
            return s[:MAX_TEXT], "review", "Some PDF pages had no extractable text. Compare with the original."
    if len(s)>MAX_TEXT:
        return s[:MAX_TEXT], "review", "Extracted text exceeded the storage limit and was truncated."
    if not any(c.isalnum() for c in s):
        return "", "review", "No readable text found. This may be an image scan; OCR is not included."
    return s, "ready", ""

def import_files(files):
    if not isinstance(files, list) or not 1 <= len(files) <= MAX_FILES:
        raise ValueError("Select between 1 and 10 PDF or DOCX files.")
    out = []
    for f in files:
        name = "Unnamed file"
        try:
            if not isinstance(f, dict) or not isinstance(f.get("name"), str):
                raise ValueError("File name missing.")
            name = "".join(c for c in f["name"].replace("\\", "/").split("/")[-1] if c.isprintable())[:180]
            ext = Path(name).suffix.lower()
            encoded = f.get("base64", "")
            if ext not in TYPES:
                raise ValueError("Only PDF and DOCX files are supported.")
            if not isinstance(encoded,str) or len(encoded)>((MAX_FILE+2)//3)*4:
                raise ValueError("File exceeds the 5 MiB limit.")
            raw = base64.b64decode(encoded, validate=True)
            if not raw or len(raw)>MAX_FILE:
                raise ValueError("File is empty or exceeds 5 MiB.")
            if ext == ".pdf" and b"%PDF-" not in raw[:1024]:
                raise ValueError("File is not a PDF.")
            if ext == ".docx":
                if not zipfile.is_zipfile(io.BytesIO(raw)):
                    raise ValueError("File is not a Word DOCX document.")
                with zipfile.ZipFile(io.BytesIO(raw)) as z:
                    if "word/document.xml" not in z.namelist():
                        raise ValueError("File is not a Word DOCX document.")
            sha = hashlib.sha256(raw).hexdigest()
            with database() as db:
                known = db.execute("SELECT id FROM cv WHERE sha=?", (sha,)).fetchone()
            if known:
                out.append(dict(name=name,status="duplicate",note="This exact file is already stored.",id=known["id"]))
                continue
            try:
                s, status, note = extract(ext, raw)
            except ImportError:
                out.append(dict(name=name,status="error",note="PDF support is not installed. Install requirements.txt and reimport this file."))
                continue
            except Exception:
                s, status, note = "", "review", "Could not extract readable text. Check the original."
            with database() as db:
                cursor = db.execute("INSERT OR IGNORE INTO cv (sha,name,ext,original,extracted,status,note,created) VALUES (?,?,?,?,?,?,?,?)",
                   (sha,name,ext,raw,s,status,note,datetime.now(timezone.utc).isoformat(timespec="seconds")))
                if not cursor.rowcount:
                    found=db.execute("SELECT id FROM cv WHERE sha=?", (sha,)).fetchone()
                    out.append(dict(name=name,status="duplicate",note="This exact file is already stored.",id=found["id"]))
                else:
                    out.append(dict(name=name,status=status,note=note,id=cursor.lastrowid))
        except (ValueError, binascii.Error, zipfile.BadZipFile) as exc:
            out.append(dict(name=name,status="error",note=str(exc)))
    return out

def list_documents():
    with database() as db:
        return [dict(r) for r in db.execute("SELECT id,name,created,status,note FROM cv ORDER BY id DESC")]

def get_document(id, original=False):
    fields = "name,ext,original" if original else "id,name,created,status,note,extracted"
    with database() as db:
        row = db.execute(f"SELECT {fields} FROM cv WHERE id=?", (id,)).fetchone()
        return dict(row) if row else None

def delete_document(id):
    with database() as db:
        db.execute("PRAGMA secure_delete=ON")
        return bool(db.execute("DELETE FROM cv WHERE id=?", (id,)).rowcount)

