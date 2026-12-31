from pydantic import BaseModel, EmailStr

class OTPResponse(BaseModel):
    message: str
    email: EmailStr


class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str

class PromptRequest(BaseModel):
    prompt : str 

class LoginRequest(BaseModel):
    email : EmailStr
    password : str



class SignUp(BaseModel):
    name : str
    email : EmailStr
    password : str

class RegistrationOTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str