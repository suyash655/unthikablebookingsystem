import qrcode
import io
import base64
import json
from jose import jwt
from datetime import datetime, timedelta
from app.core.config import settings
from app.core.security import ALGORITHM

def generate_signed_qr_payload(booking_reference: str, booking_id: str) -> str:
    expire = datetime.utcnow() + timedelta(days=365) # Valid for a year or specific event time
    to_encode = {
        "exp": expire,
        "booking_reference": booking_reference,
        "booking_id": booking_id
    }
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return json.dumps({
        "booking_reference": booking_reference,
        "sig": encoded_jwt
    })

def generate_qr_code_base64(data: str) -> str:
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr = img_byte_arr.getvalue()
    
    return base64.b64encode(img_byte_arr).decode('utf-8')
