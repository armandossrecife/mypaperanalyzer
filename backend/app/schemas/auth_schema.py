from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional

class UserBase(BaseModel):
    name: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

    @field_validator('password')
    @classmethod
    def validate_password(cls, value):
        return validate_new_password(value)

def validate_new_password(value: str) -> str:
    if len(value) < 8 or len(value.encode('utf-8')) > 72:
        raise ValueError('A senha deve ter pelo menos 8 caracteres e no máximo 72 bytes UTF-8')
    return value

class PasswordChange(BaseModel):
    current_password: str
    new_password: str

    @field_validator('current_password')
    @classmethod
    def validate_current_password(cls, value):
        if not value:
            raise ValueError('Informe a senha atual')
        return value

    @field_validator('new_password')
    @classmethod
    def validate_password(cls, value):
        return validate_new_password(value)

class UserResponse(UserBase):
    id: int
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None
