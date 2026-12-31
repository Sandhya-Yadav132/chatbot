from fastapi import FastAPI, Depends, HTTPException

from app.services.chatbot import generate_response
from app.models.models import User
from app.database.databases import Base, engine, get_db
from sqlalchemy.orm import Session
from app.core.auth import hash_password, verify_password
from app.models.models import LoginOTP, RegistrationOTP
from app.schemas.schemas import LoginRequest, PromptRequest, SignUp, OTPResponse, OTPVerifyRequest, RegistrationOTPVerifyRequest

from app.services.otp_service import (
    generate_otp,
    hash_otp,
    get_otp_expiry,
    verify_otp
)

from app.services.email_service import (
    send_registration_email,
    send_otp_email
)

from datetime import datetime, timezone

from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.exc import IntegrityError


app = FastAPI(
    title="My First Chatbot"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get("/")
def home():
    return{ "message" : "Hello welcome in my chatbot"}

@app.post("/chatbot")
def chat(request : PromptRequest):

    result = generate_response(request.prompt)

    return {
         "success" : True,
         "response" : result
    }


@app.post("/signup", response_model=OTPResponse)
def signup(request: SignUp, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(
        User.email == request.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    otp = generate_otp()

    pending_registration = RegistrationOTP(
        name=request.name,
        email=request.email,
        hashed_password=hash_password(request.password),
        otp_hash=hash_otp(otp),
        expires_at=get_otp_expiry()
    )

    try:
        db.add(pending_registration)
        db.commit()
    except Exception:
        db.rollback()
        raise

    try:
        send_otp_email(
            to_email=request.email,
            name=request.name,
            otp=otp
        )
    except Exception:
        pending_registration.used_at = datetime.now(timezone.utc)
        db.commit()

        raise HTTPException(
            status_code=503,
            detail="Unable to send OTP email. Please try again."
        )

    return {
        "message": "Registration OTP sent successfully. Please verify your email.",
        "email": request.email
    }




@app.post("/login", response_model=OTPResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):

    
    existing_user = db.query(User).filter(
        User.email == request.email
    ).first()

    
    if not existing_user or not verify_password(
        request.password,
        existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    
    db.query(LoginOTP).filter(
        LoginOTP.user_id == existing_user.id,
        LoginOTP.used_at.is_(None)
    ).update(
        {"used_at": datetime.now(timezone.utc)},
        synchronize_session=False
    )

    
    otp = generate_otp()

    
    new_otp = LoginOTP(
        user_id=existing_user.id,
        otp_hash=hash_otp(otp),
        expires_at=get_otp_expiry()
    )

    try:
        db.add(new_otp)
        db.commit()
    except Exception:
        db.rollback()
        raise

    
    try:
        send_otp_email(
            to_email=existing_user.email,
            name=existing_user.name,
            otp=otp
        )

    except Exception:
        new_otp.used_at = datetime.now(timezone.utc)
        db.commit()

        raise HTTPException(
            status_code=503,
            detail="Unable to send OTP email. Please try again."
        )

    
    return {
        "message": "OTP sent successfully. Please verify your email.",
        "email": existing_user.email
    }




@app.post("/verify-otp")
def verify_login_otp(
    request: OTPVerifyRequest,
    db: Session = Depends(get_db)
):

    
    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    
    otp_record = db.query(LoginOTP).filter(
        LoginOTP.user_id == user.id
    ).order_by(
        LoginOTP.created_at.desc()
    ).first()

    if not otp_record:
        raise HTTPException(
            status_code=400,
            detail="No OTP found. Please login again."
        )

    
    if otp_record.attempts >= 5:
        raise HTTPException(
            status_code=429,
            detail="Maximum OTP attempts exceeded. Please login again."
        )

    
    if otp_record.used_at is not None:
        raise HTTPException(
            status_code=400,
            detail="OTP already used. Please login again."
        )

    
    now = datetime.now(timezone.utc)
    expiry = otp_record.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= now:
        otp_record.used_at = now
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="OTP has expired. Please login again."
        )

    
    if not verify_otp(request.otp, otp_record.otp_hash):

        otp_record.attempts += 1

        if otp_record.attempts >= 5:
            otp_record.used_at = now

        db.commit()

        raise HTTPException(
            status_code=401,
            detail="Invalid OTP"
        )

    
    otp_record.used_at = now
    db.commit()

    return {
        "message": "OTP verified successfully. Email verification complete.",
        "email": user.email
    }


@app.post("/verify-registration-otp")
def verify_registration_otp(
    request: RegistrationOTPVerifyRequest,
    db: Session = Depends(get_db)
):
    pending = db.query(RegistrationOTP).filter(
        RegistrationOTP.email == request.email
    ).order_by(
        RegistrationOTP.created_at.desc()
    ).first()

    if not pending:
        raise HTTPException(
            status_code=404,
            detail="No pending registration found. Please signup again."
        )

    if pending.used_at is not None:
        raise HTTPException(
            status_code=400,
            detail="OTP already used. Please signup again."
        )

    if pending.attempts >= 5:
        raise HTTPException(
            status_code=429,
            detail="Maximum OTP attempts exceeded. Please signup again."
        )

    now = datetime.now(timezone.utc)
    expiry = pending.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= now:
        pending.used_at = now
        db.commit()
        raise HTTPException(
            status_code=400,
            detail="OTP has expired. Please signup again."
        )

    if not verify_otp(request.otp, pending.otp_hash):
        pending.attempts += 1

        if pending.attempts >= 5:
            pending.used_at = now

        db.commit()

        raise HTTPException(
            status_code=401,
            detail="Invalid OTP"
        )

    existing_user = db.query(User).filter(
        User.email == pending.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    new_user = User(
        name=pending.name,
        email=pending.email,
        hashed_password=pending.hashed_password
    )

    try:
        db.add(new_user)
        pending.used_at = now
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already registered."
        )

    except Exception:
        db.rollback()
        raise

    try:
        send_registration_email(
            to_email=new_user.email,
            name=new_user.name
        )
    except Exception as e:
        print(f"Registration email failed: {e}")

    return {
        "message": "Registration successful. Email verified.",
        "email": new_user.email
    }
