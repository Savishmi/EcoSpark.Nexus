from datetime import date
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, func, desc
from .config import settings
from .database import Base, engine, get_db
from .models import User, Equipment, Document, Activity
from .schemas import UserCreate, UserOut, Login, EquipmentIn, EquipmentOut, AssignIn, ActivityOut
from .security import hash_password, verify_password, create_token, current_user, require_roles

Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv", ".png", ".jpg", ".jpeg", ".webp"}

def log(db: Session, user: User, action: str, detail: str):
    db.add(Activity(actor_id=user.id, action=action, detail=detail)); db.commit()

@app.get("/api/health")
def health(): return {"status": "ok", "service": "EcoSpark Nexus"}

@app.post("/api/auth/login")
def login(payload: Login, db: Session = Depends(get_db)):
    user = db.query(User).filter(func.lower(User.email) == payload.email.lower()).first()
    if not user or not user.active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Email or password is incorrect")
    return {"access_token": create_token(user.id), "token_type": "bearer", "user": UserOut.model_validate(user)}

@app.get("/api/auth/me", response_model=UserOut)
def me(user: User = Depends(current_user)): return user

@app.post("/api/users", response_model=UserOut, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db), admin: User = Depends(require_roles("admin"))):
    if payload.role not in {"admin", "manager", "staff"}: raise HTTPException(400, "Invalid role")
    if db.query(User).filter(func.lower(User.email) == payload.email.lower()).first(): raise HTTPException(409, "Email already exists")
    user = User(name=payload.name, email=payload.email, password_hash=hash_password(payload.password), role=payload.role)
    db.add(user); db.commit(); db.refresh(user); log(db, admin, "Staff member created", user.name)
    return user

@app.get("/api/users", response_model=list[UserOut])
def users(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(User).filter(User.active == True).order_by(User.name).all()

@app.get("/api/equipment", response_model=list[EquipmentOut])
def equipment(q: str = "", category: str = "", status: str = "", db: Session = Depends(get_db), user: User = Depends(current_user)):
    query = db.query(Equipment)
    if q: query = query.filter(or_(Equipment.name.ilike(f"%{q}%"), Equipment.asset_tag.ilike(f"%{q}%")))
    if category: query = query.filter(Equipment.category == category)
    if status: query = query.filter(Equipment.status == status)
    return query.order_by(desc(Equipment.created_at)).all()

@app.post("/api/equipment", response_model=EquipmentOut, status_code=201)
def add_equipment(payload: EquipmentIn, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    if payload.status not in {"available", "assigned", "maintenance", "retired"}: raise HTTPException(400, "Invalid equipment status")
    item = Equipment(**payload.model_dump())
    db.add(item)
    try: db.commit()
    except Exception: db.rollback(); raise HTTPException(409, "Asset tag must be unique")
    db.refresh(item); log(db, user, "Equipment added", item.name); return item

@app.patch("/api/equipment/{item_id}", response_model=EquipmentOut)
def update_equipment(item_id: int, payload: EquipmentIn, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    item = db.get(Equipment, item_id)
    if not item: raise HTTPException(404, "Equipment not found")
    for key, value in payload.model_dump().items(): setattr(item, key, value)
    db.commit(); db.refresh(item); log(db, user, "Equipment updated", item.name); return item

@app.delete("/api/equipment/{item_id}")
def delete_equipment(item_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    item = db.get(Equipment, item_id)
    if not item: raise HTTPException(404, "Equipment not found")
    name = item.name; db.delete(item); db.commit(); log(db, user, "Equipment deleted", name); return {"message": "Equipment deleted"}

@app.post("/api/equipment/{item_id}/assign", response_model=EquipmentOut)
def assign(item_id: int, payload: AssignIn, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    item = db.get(Equipment, item_id); assignee = db.get(User, payload.user_id)
    if not item or not assignee or not assignee.active: raise HTTPException(404, "Equipment or staff member not found")
    if item.status == "maintenance" or item.status == "retired": raise HTTPException(400, "This item cannot be assigned")
    item.assigned_to = assignee.id; item.status = "assigned"; item.due_date = payload.due_date
    db.commit(); db.refresh(item); log(db, user, "Equipment assigned", f"{item.name} → {assignee.name}"); return item

@app.post("/api/equipment/{item_id}/return", response_model=EquipmentOut)
def return_item(item_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    item = db.get(Equipment, item_id)
    if not item: raise HTTPException(404, "Equipment not found")
    item.assigned_to = None; item.due_date = None; item.status = "available"
    db.commit(); db.refresh(item); log(db, user, "Equipment returned", item.name); return item

@app.get("/api/documents")
def documents(q: str = "", db: Session = Depends(get_db), user: User = Depends(current_user)):
    query = db.query(Document)
    if q: query = query.filter(Document.original_name.ilike(f"%{q}%"))
    return [{"id": d.id, "name": d.original_name, "category": d.category, "content_type": d.content_type, "size": d.size, "uploaded_at": d.uploaded_at, "starred": d.starred, "uploader": d.uploader.name} for d in query.order_by(desc(Document.uploaded_at)).all()]

@app.post("/api/documents", status_code=201)
async def upload_document(file: UploadFile = File(...), category: str = Form("General"), db: Session = Depends(get_db), user: User = Depends(current_user)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS: raise HTTPException(415, "This file type is not allowed")
    data = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(data) > settings.max_upload_mb * 1024 * 1024: raise HTTPException(413, f"File exceeds {settings.max_upload_mb} MB limit")
    stored = f"{uuid4().hex}{suffix}"
    (settings.upload_path / stored).write_bytes(data)
    doc = Document(original_name=Path(file.filename).name, stored_name=stored, category=category[:80], content_type=file.content_type or "application/octet-stream", size=len(data), uploaded_by=user.id)
    db.add(doc); db.commit(); db.refresh(doc); log(db, user, "Document uploaded", doc.original_name)
    return {"id": doc.id, "name": doc.original_name, "size": doc.size}

@app.get("/api/documents/{doc_id}/download")
def download(doc_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    doc = db.get(Document, doc_id)
    if not doc: raise HTTPException(404, "Document not found")
    path = settings.upload_path / doc.stored_name
    if not path.is_file(): raise HTTPException(404, "Stored file is missing")
    return FileResponse(path, filename=doc.original_name, media_type=doc.content_type)

@app.patch("/api/documents/{doc_id}/star")
def star(doc_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    doc = db.get(Document, doc_id)
    if not doc: raise HTTPException(404, "Document not found")
    doc.starred = not doc.starred; db.commit(); return {"starred": doc.starred}

@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    doc = db.get(Document, doc_id)
    if not doc: raise HTTPException(404, "Document not found")
    path = settings.upload_path / doc.stored_name
    if path.exists(): path.unlink()
    name = doc.original_name; db.delete(doc); db.commit(); log(db, user, "Document deleted", name); return {"message": "Document deleted"}

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db), user: User = Depends(current_user)):
    counts = {"equipment": db.query(Equipment).count(), "available": db.query(Equipment).filter(Equipment.status == "available").count(), "assigned": db.query(Equipment).filter(Equipment.status == "assigned").count(), "maintenance": db.query(Equipment).filter(Equipment.status == "maintenance").count(), "documents": db.query(Document).count(), "staff": db.query(User).filter(User.active == True).count(), "overdue": db.query(Equipment).filter(Equipment.status == "assigned", Equipment.due_date < date.today()).count()}
    recent = db.query(Activity).order_by(desc(Activity.created_at)).limit(8).all()
    return {**counts, "recent": [ActivityOut.model_validate(x) for x in recent]}

@app.get("/api/activity", response_model=list[ActivityOut])
def activity(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(Activity).order_by(desc(Activity.created_at)).limit(100).all()
