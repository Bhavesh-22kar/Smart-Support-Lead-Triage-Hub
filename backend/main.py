from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel, Field, EmailStr, model_validator
from typing import Optional

from database import get_db
from models import Inquiry
from ai_service import analyze_inquiry


app = FastAPI(
    title="Smart Support & Lead Triage Hub",
    description="AI-powered customer inquiry management system",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


class InquiryRequest(BaseModel):

    customer_name: str = Field(min_length=2, max_length=150)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=20)
    message: str = Field(min_length=5)

    @model_validator(mode="after")
    def validate_contact(self):
        if not self.email and not self.phone:
            raise ValueError("Email or phone is required")
        return self


class StatusRequest(BaseModel):
    status: str


@app.get("/")
def home():
    return {"message": "Smart Support & Lead Triage Hub API Running"}


@app.post("/api/inquiries")
def create_inquiry(
    data: InquiryRequest,
    db: Session = Depends(get_db)
):

    ai_result = analyze_inquiry(
        data.customer_name,
        data.message
    )

    inquiry = Inquiry(
        customer_name=data.customer_name,
        email=str(data.email) if data.email else None,
        phone=data.phone,
        message=data.message,
        category=ai_result["category"],
        urgency=ai_result["urgency"],
        summary=ai_result["summary"],
        suggested_reply=ai_result["suggested_reply"],
        status="New"
    )

    try:
        db.add(inquiry)
        db.commit()
        db.refresh(inquiry)
        return inquiry

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save inquiry"
        )


@app.get("/api/inquiries")
def get_inquiries(db: Session = Depends(get_db)):

    return db.query(Inquiry).order_by(
        desc(Inquiry.created_at)
    ).all()


@app.get("/api/inquiries/{inquiry_id}")
def get_inquiry(
    inquiry_id: int,
    db: Session = Depends(get_db)
):

    inquiry = db.query(Inquiry).filter(
        Inquiry.id == inquiry_id
    ).first()

    if not inquiry:
        raise HTTPException(404, "Inquiry not found")

    return inquiry


@app.patch("/api/inquiries/{inquiry_id}/status")
def update_status(
    inquiry_id: int,
    data: StatusRequest,
    db: Session = Depends(get_db)
):

    if data.status not in ["New", "Reviewed", "Resolved"]:
        raise HTTPException(400, "Invalid status")

    inquiry = db.query(Inquiry).filter(
        Inquiry.id == inquiry_id
    ).first()

    if not inquiry:
        raise HTTPException(404, "Inquiry not found")

    inquiry.status = data.status
    db.commit()
    db.refresh(inquiry)

    return {"message": "Status updated", "status": inquiry.status}


@app.get("/api/dashboard/stats")
def dashboard_stats(db: Session = Depends(get_db)):

    inquiries = db.query(Inquiry).all()

    return {
        "total": len(inquiries),
        "new": sum(i.status == "New" for i in inquiries),
        "reviewed": sum(i.status == "Reviewed" for i in inquiries),
        "resolved": sum(i.status == "Resolved" for i in inquiries),
        "high_priority": sum(i.urgency == "High" for i in inquiries)
    }