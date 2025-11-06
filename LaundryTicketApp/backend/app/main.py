from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from .database import SessionLocal, engine
from . import models, schemas, auth, s3_utils, excel_utils, otp_utils
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import StreamingResponse
import io

models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="Laundry Ticket API")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Register
@app.post("/register")
async def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.login_id==user.login_id).first():
        raise HTTPException(status_code=400, detail="Login ID already exists")
    hashed = auth.hash_password(user.password)
    u = models.User(
        login_id = user.login_id,
        hashed_password = hashed,
        name = user.name,
        email = user.email,
        phone = user.phone,
        age = user.age,
        dob = user.dob,
        gender = user.gender,
        address = user.address,
        upi_id = user.upi_id
    )
    db.add(u); db.commit(); db.refresh(u)
    # create otp and (send via email/sms - placeholder)
    code = otp_utils.create_otp(u.login_id)
    print("OTP for",u.login_id,code)  # in real: send via SES/SNS
    return {"msg":"registered, verify OTP sent to email/phone"}

# Verify OTP
@app.post("/verify-otp")
async def verify_otp(login_id: str = Form(...), code: str = Form(...)):
    ok = otp_utils.verify_otp(login_id, code)
    if not ok:
        raise HTTPException(400, "Invalid OTP")
    return {"msg":"verified"}

# Login
@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.login_id==form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = auth.create_access_token({"sub": user.login_id, "user_id": user.id, "is_admin": user.is_admin})
    return {"access_token": token, "token_type":"bearer"}

# List tickets (all)
@app.get("/tickets")
def get_tickets(skip: int=0, limit: int=100, db: Session = Depends(get_db)):
    tickets = db.query(models.Ticket).offset(skip).limit(limit).all()
    return [schemas.TicketOut.from_orm(t) for t in tickets]

# Ticket Detail
@app.get("/tickets/{ticket_no}")
def ticket_detail(ticket_no: str, db: Session = Depends(get_db)):
    t = db.query(models.Ticket).filter(models.Ticket.ticket_no==ticket_no).first()
    if not t: raise HTTPException(404,"Ticket not found")
    return schemas.TicketOut.from_orm(t)

# Buy ticket (user indicates paid via UPI external app) -> set pending and buyer info
@app.post("/tickets/{ticket_no}/buy")
def buy_ticket(ticket_no: str, buyer_login: str = Form(...), buyer_upi: str = Form(...), db: Session = Depends(get_db)):
    t = db.query(models.Ticket).filter(models.Ticket.ticket_no==ticket_no).first()
    if not t: raise HTTPException(404,"Ticket not found")
    if t.status != "available":
        raise HTTPException(400, "Ticket not available")
    buyer = db.query(models.User).filter(models.User.login_id==buyer_login).first()
    if not buyer: raise HTTPException(404,"Buyer not found")
    t.buyer = buyer
    t.status = "pending"
    buyer.upi_id = buyer_upi
    db.add(t); db.add(buyer); db.commit()
    # update master excel on S3
    excel_utils.generate_master_excel(session=None, db=db)
    # return UPI deep link for client to open (client will use it to open UPI app)
    upi_link = f"upi://pay?pa={buyer_upi}&pn={buyer.name}&am={t.price}&cu=INR"
    return {"msg":"Marked pending, open upi link to pay", "upi_link": upi_link}

# Admin: set price (example: change price for ticket range)
@app.post("/admin/set-price")
def admin_set_price(range_start: int = Form(...), range_end: int = Form(...), price: int = Form(...), db: Session = Depends(get_db)):
    # ticket numbers assumed numeric; convert
    tickets = db.query(models.Ticket).filter(models.Ticket.ticket_no >= str(range_start)).filter(models.Ticket.ticket_no <= str(range_end)).all()
    for t in tickets:
        t.price = price
        db.add(t)
    db.commit()
    excel_utils.generate_master_excel(session=None, db=db)
    return {"msg":"Prices updated", "count": len(tickets)}

# Admin download master excel
@app.get("/admin/master-download")
def master_download(db: Session = Depends(get_db)):
    from .s3_utils import s3, S3_BUCKET
    key = excel_utils.MASTER_KEY
    obj = s3.get_object(Bucket=S3_BUCKET, Key=key)
    data = obj['Body'].read()
    return StreamingResponse(io.BytesIO(data), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition":"attachment; filename=master_data.xlsx"})
