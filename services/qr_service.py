"""
QR Code Service — generation and ID card rendering.
"""

import io
import os
import qrcode
from PIL import Image, ImageDraw, ImageFont
from typing import Optional


class QRService:
    """Handles QR code generation and ID card creation."""

    @staticmethod
    def generate_qr(data: str, size: int = 250) -> Image.Image:
        """Generate a QR code image from data string."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=2,
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#1a1a2e", back_color="white").convert("RGB")
        img = img.resize((size, size), Image.LANCZOS)
        return img

    @staticmethod
    def generate_qr_bytes(data: str, size: int = 250) -> bytes:
        """Generate QR code and return as PNG bytes."""
        img = QRService.generate_qr(data, size)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        return buffer.getvalue()

    @staticmethod
    def generate_id_card(emp_id: str, name: str, department: str,
                         title: str = "Staff", photo_path: str = None, 
                         qr_data: str = None) -> Image.Image:
        """Generate a premium, ultra-minimalist printable employee ID card."""
        # 1. Base Setup (CR80 standard aspect ratio ~1014x638)
        width, height = 1014, 638
        card = Image.new("RGB", (width, height), "#FFFFFF")
        draw = ImageDraw.Draw(card)

        # 2. Left side accent bar
        accent_color = "#3B82F6" # Tech blue
        draw.rectangle([0, 0, 16, height], fill=accent_color)

        # 3. Typography Setup
        def get_font(size, bold=False):
            fonts_normal = ["Inter-Regular.ttf", "Roboto-Regular.ttf", "Arial.ttf", "Helvetica"]
            fonts_bold = ["Inter-Bold.ttf", "Roboto-Bold.ttf", "Arial Bold.ttf", "Helvetica-Bold"]
            font_list = fonts_bold if bold else fonts_normal
            for f in font_list:
                try:
                    return ImageFont.truetype(f, size)
                except OSError:
                    continue
            return ImageFont.load_default()

        font_company = get_font(28, bold=True)
        font_name = get_font(52, bold=True)
        font_role = get_font(26, bold=False)
        font_label = get_font(18, bold=False)
        font_value = get_font(22, bold=True)

        # 4. Top Company Name
        draw.text((64, 48), "TEXVALLEY", fill="#1E293B", font=font_company)
        draw.text((64, 82), "CORPORATE ID", fill="#64748B", font=font_label)

        # 5. Circular Photo (Left Aligned)
        photo_x = 64
        photo_y = 150
        diameter = 180

        # Create a circle mask
        mask = Image.new('L', (diameter, diameter), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.ellipse((0, 0, diameter, diameter), fill=255)

        if photo_path and os.path.exists(photo_path):
            try:
                photo = Image.open(photo_path).convert("RGBA")
                # Center crop to square
                img_w, img_h = photo.size
                min_dim = min(img_w, img_h)
                left = (img_w - min_dim) / 2
                top = (img_h - min_dim) / 2
                photo = photo.crop((left, top, left + min_dim, top + min_dim))
                photo = photo.resize((diameter, diameter), Image.LANCZOS)
                
                # Apply mask to make it circular
                circular_img = Image.new('RGBA', (diameter, diameter), (0, 0, 0, 0))
                circular_img.paste(photo, (0, 0), mask=mask)
                
                # Combine to main card
                card.paste(circular_img, (photo_x, photo_y), circular_img)
                
                # Very subtle gray outline around circle
                draw.ellipse([photo_x, photo_y, photo_x + diameter, photo_y + diameter], outline="#E2E8F0", width=2)
            except Exception:
                pass
        else:
            # Initials Placeholder
            draw.ellipse([photo_x, photo_y, photo_x + diameter, photo_y + diameter], fill="#F1F5F9", outline="#E2E8F0", width=2)
            
            # Draw Initials
            initials = "".join([part[0].upper() for part in name.split() if part][:2]) if name else "??"
            init_font = get_font(72, bold=True)
            # Center the initials
            bbox = draw.textbbox((0, 0), initials, font=init_font) if hasattr(draw, 'textbbox') else (0, 0, 60, 60)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            draw.text((photo_x + (diameter - tw) // 2, photo_y + (diameter - th) // 2 - 8), initials, fill="#94A3B8", font=init_font)

        # 6. Main Employee Info Group
        info_x = 280
        info_y_base = 180
        
        # Name
        formatted_name = name.title() if name else "First Last"
        draw.text((info_x, info_y_base), formatted_name, fill="#0F172A", font=font_name)
        
        # Role & Department stacked
        draw.text((info_x, info_y_base + 70), title if title else "Staff", fill="#334155", font=font_role)
        draw.text((info_x, info_y_base + 105), department if department else "Department", fill="#64748B", font=font_role)

        # 7. Bottom Key-Value Details
        bottom_y = height - 120
        
        draw.text((64, bottom_y), "EMPLOYEE ID", fill="#94A3B8", font=font_label)
        draw.text((64, bottom_y + 25), emp_id if emp_id else "EMP-####", fill="#0F172A", font=font_value)
        
        # 8. QR Code (Aligned opposite to left-side profile photo)
        qr_size = 180
        # Right align with 64px padding to match left padding
        qr_x = width - qr_size - 64
        # Align top with circular photo (y=150)
        qr_y = 150
        
        qr_img = QRService.generate_qr(qr_data or emp_id, qr_size)
        card.paste(qr_img, (qr_x, qr_y))

        # Bottom horizontal subtle line connecting the layout
        draw.line([64, bottom_y - 20, width - 64, bottom_y - 20], fill="#F1F5F9", width=2)
        
        # Outer Border
        draw.rectangle([0, 0, width - 1, height - 1], outline="#E2E8F0", width=1)

        return card

    @staticmethod
    def id_card_to_bytes(card: Image.Image) -> bytes:
        """Convert ID card image to PNG bytes."""
        buffer = io.BytesIO()
        card.save(buffer, format="PNG")
        return buffer.getvalue()
