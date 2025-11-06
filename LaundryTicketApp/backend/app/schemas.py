from pydantic import BaseModel, EmailStr
from typing import Optional

class UserCreate(BaseModel):
    login_id: str
    password: str
    name: str
    email: EmailStr
    phone: str
    age: Optional[int] = None
    dob: Optional[str] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    upi_id: Optional[str] = None

class UserOut(BaseModel):
    id: int
    login_id: str
    name: str
    email: str
    phone: str

    class Config:
        orm_mode = True

class TicketOut(BaseModel):
    ticket_no: str
    price: int
    start_date: str
    end_date: str
    status: str
    prize_rank: Optional[str] = None
    class Config:
        orm_mode = True
 
