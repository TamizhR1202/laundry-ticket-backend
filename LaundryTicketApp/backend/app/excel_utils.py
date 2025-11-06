import pandas as pd
from io import BytesIO
from .s3_utils import s3, S3_BUCKET

MASTER_KEY = "master/master_data.xlsx"

def generate_master_excel(session, db):
    # session is DB session
    from .models import Ticket, User
    q = db.query(Ticket).all()
    rows = []
    for t in q:
        buyer_name = t.buyer.name if t.buyer else ""
        buyer_id = t.buyer.login_id if t.buyer else ""
        buyer_email = t.buyer.email if t.buyer else ""
        buyer_phone = t.buyer.phone if t.buyer else ""
        buyer_upi = t.buyer.upi_id if t.buyer else ""
        rows.append({
            "Ticket ID": t.ticket_no,
            "Price": t.price,
            "Buyer Name": buyer_name,
            "Buyer ID": buyer_id,
            "Buyer Email": buyer_email,
            "Buyer Phone": buyer_phone,
            "Buyer UPI": buyer_upi,
            "Status": t.status,
            "Prize Rank": t.prize_rank or ""
        })
    df = pd.DataFrame(rows)
    with BytesIO() as b:
        df.to_excel(b, index=False)
        b.seek(0)
        s3.upload_fileobj(b, S3_BUCKET, MASTER_KEY)
    return True
 
