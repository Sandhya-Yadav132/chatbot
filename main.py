from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from chatbot import generate_response
from models import User
from databases import Base, engine, get_db
from sqlalchemy.orm import Session
from auth import hash_password, verify_password
from email_service import send_registration_email


class PromptRequest(BaseModel):
    prompt : str 

class LoginRequest(BaseModel):
    email : EmailStr
    password : str

class LoginResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = {"from_attributes": True}

class SignUp(BaseModel):
    name : str
    email : EmailStr
    password : str

app = FastAPI(
    title="My First Chatbot"
)


Base.metadata.create_all(bind =engine)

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

@app.post("/signup")
def signup(request: SignUp, db : Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == request.email).first()

    if existing_user:
        raise HTTPException(
            status_code= 409,
            detail="Email already exists"
        )

    new_user = User(
        name = request.name,
        email = request.email,
        hashed_password = hash_password(request.password)
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except Exception:
        db.rollback
        raise

    try:
        send_registration_email(
            to_email=new_user.email, name=new_user.name
        )
        email_status = "Email sent successfully"

    except Exception as e:
        print(f"Email sending failed: {e}")
        email_status = "Registration successful, but email could not be sent"

    return {"message" : "Registered succesfully!",
            "email_status": email_status
            }


@app.post("/login", response_model=LoginResponse)
def login(request : LoginRequest, db : Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == request.email).first()

    if not existing_user or not verify_password(
        request.password,
        existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )
    
    return existing_user

    