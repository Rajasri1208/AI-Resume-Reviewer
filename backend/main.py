# main.py
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from database import Base, engine
import models
from sqlalchemy.orm import Session
from resume_parser import extract_text
from ats_score import calculate_section_scores
from suggestions import generate_suggestions
from improved_resume import generate_improved_resume
from auth import (
    get_db, get_password_hash, create_access_token,
    authenticate_user, get_current_user
)
from datetime import timedelta
import os

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS (open for dev, restrict later)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Pydantic Models ----------
class SignupRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ImprovedTextRequest(BaseModel):
    improved_text: str
    filename: str = "Improved_Resume.docx"
    template: str | None = "simple"

# ---------- Auth ----------
@app.post("/signup")
def signup(req: SignupRequest, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.username == req.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    hashed = get_password_hash(req.password)
    user = models.User(username=req.username, hashed_password=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "User created"}

@app.post("/login", response_model=TokenResponse)
def login(req: SignupRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, req.username, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    access_token_expires = timedelta(minutes=60 * 24)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token}

# ---------- Resume Analyzer ----------
@app.post("/analyze_resume")
async def analyze_resume(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        contents = await file.read()
        text = extract_text(contents, file.filename)
        if not text.strip():
            return JSONResponse(status_code=400, content={"error": "Could not extract text from file"})

        section_scores = calculate_section_scores(text)
        suggestions = generate_suggestions(text)
        improved_resume = text + "\n\nAPPLIED SUGGESTIONS:\n" + "\n".join(suggestions)

        # Collect templates (builtin + templates folder)
        templates = ["simple", "modern"]
        templates_dir = os.path.join(os.path.dirname(__file__), "templates")
        if os.path.exists(templates_dir):
            templates += [f for f in os.listdir(templates_dir) if f.lower().endswith(".docx")]

        return {
            "ats_score": section_scores["overall"],
            "section_scores": section_scores,
            "suggestions": suggestions,
            "improved_text": improved_resume,
            "available_templates": templates,
        }
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# ---------- DOCX Generator ----------
@app.post("/generate_docx")
async def generate_docx(req: ImprovedTextRequest):
    try:
        output_path = generate_improved_resume(
            req.improved_text,
            req.filename,
            template=req.template or "simple"
        )
        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=req.filename,
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# ---------- Save Resume ----------
@app.post("/save_resume")
def save_resume(
    req: ImprovedTextRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        resume = models.Resume(
            owner_id=current_user.id,
            filename=req.filename,
            improved_text=req.improved_text,
            template=req.template,
        )
        db.add(resume)
        db.commit()
        db.refresh(resume)
        return {"message": "Saved", "resume_id": resume.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------- List Resumes ----------
@app.get("/my_resumes")
def my_resumes(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resumes = db.query(models.Resume).filter(
        models.Resume.owner_id == current_user.id
    ).all()
    result = [
        {
            "id": r.id,
            "filename": r.filename,
            "created_at": r.created_at.isoformat(),
            "template": r.template,
        }
        for r in resumes
    ]
    return {"resumes": result}

# ---------- Download Resume ----------
@app.get("/download_resume/{resume_id}")
def download_resume(
    resume_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(models.Resume).filter(
        models.Resume.id == resume_id,
        models.Resume.owner_id == current_user.id
    ).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    path = generate_improved_resume(
        resume.improved_text,
        f"saved_resume_{resume.id}.docx",
        template=resume.template or "simple",
    )
    return FileResponse(
        path,
        filename=resume.filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )






