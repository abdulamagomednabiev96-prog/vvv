import urllib.parse
import io
import qrcode
from app.config import config

def generate_vless_url(uuid: str, botname: str, username: str) -> str:
    """Генерирует ссылку vless:// для Reality."""
    remark = f"{botname}-{username}"
    
    params = {
        "type": "tcp",
        "security": "reality",
        "pbk": config.reality_public_key,
        "fp": "chrome",
        "sni": config.reality_domain,
        "sid": config.reality_short_id,
        "spx": "/",
        "flow": "xtls-rprx-vision"
    }
    
    query_string = urllib.parse.urlencode(params)
    remark_encoded = urllib.parse.quote(remark)
    
    vless_url = f"vless://{uuid}@{config.vpn_host}:{config.vpn_port}?{query_string}#{remark_encoded}"
    return vless_url

def generate_qr_code(data: str) -> io.BytesIO:
    """Генерирует QR-код и возвращает его в виде BytesIO для отправки."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    bio = io.BytesIO()
    img.save(bio, format="PNG")
    bio.seek(0)
    return bio
