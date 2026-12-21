import streamlit as st
import streamlit.components.v1 as components
import os
import base64
import json

st.set_page_config(
    page_title="Couple Gift Snakes and Ladders",
    page_icon="🎄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==============================================================================
# 1. โซนตั้งค่าข้อมูลในเกม (แก้ไขคำสั่ง / กติกา / ค่าบังคับใน Mode พิเศษ ได้ตรงนี้เลย)
# ==============================================================================

# กติกา 5 ข้อที่จะแสดงหน้าแรก
GAME_RULES = [
    "1. For Male: Do you dare to paid aroud $500 for your couple",
    "2. For Female: Do you dare to complete lovely activity for your couple",
    "3. Prize Payout: Female Score - Male Score",
    "4. Female Score: Number of spaces moved × 2 for do, × 0 for don't",
    "5. Male Score: Number of spaces moved × 1 for do, × 0 for don't",
    "6. Joint activity refusal by either player: -$50 prize. (Note for outside calculate)"
]

# ชุดคำสั่ง Normal Mode แบ่งตาม 3 Tier (ไม่ซ้ำกันในแต่ละเกม)
TIER_COMMANDS = {
    "tier1": [  # ตาเดินที่ 1-4 ของแต่ละคน (รอบรวม 1-8)
        "ทำหน้าตลกที่สุดให้ดู 5 วินาที",
        "ชมผู้เล่นอีกคน 1 อย่างแบบจริงใจ",
        "เต้นท่าไก่ย่าง 30 วินาที",
        "พูดประโยค 'ฉันรักเธอที่สุด' แบบซึนเดระ",
        "กอดผู้เล่นอีกคน 1 ครั้ง",
        "เล่าเรื่องตลกสั้นๆ 1 เรื่อง",
        "ร้องเพลง Jingle Bells 1 นาที",
        "ทำท่าซูเปอร์ฮีโร่โพสท่าค้างไว้ 10 วินาที ให้เพื่อนถ่าย",
    ],
    "tier2": [  # ตาเดินที่ 5-8 ของแต่ละคน (รอบรวม 9-16)
        "ลุกนั่ง (Squat) 5 ครั้งพร้อมนับเป็นภาษาอังกฤษ",
        "เล่าความลับเล็กๆ ที่อีกคนยังไม่รู้ 1 เรื่อง",
        "ทำเสียงสัตว์ 3 ชนิดติดต่อกัน",
        "ทายใจผู้เล่นอีกคนว่าชอบสีอะไรที่สุดในตอนนี้",
        "นวดไหล่ให้ผู้เล่นอีกคน 15 วินาที",
        "พูดคำว่า 'Silly Santa' 5 รอบให้เร็วที่สุดโดยไม่ลิ้นพัน",
        "เดินถอยหลัง 5 ก้าวพร้อมยิ้มกว้างๆ",
        "ให้คะแนนความน่ารักของอีกคนเต็ม 10 พร้อมเหตุผล",
    ],
    "tier3": [  # ตาเดินที่ 9 เป็นต้นไป (รอบรวม 17+)
        "สัญญาว่าจะทำอะไรดีๆ ให้อีกคน 1 อย่างหลังจบเกม",
        "โชว์ท่าเต้นสุดฮา 15 วินาที",
        "พูดขอบคุณอีกคนสำหรับช่วงเวลาดีๆ ในปีนี้",
        "ทำท่าเดินแบบนางแบบ/นายแบบ 1 รอบห้อง",
        "แร็ปสด 1 ประโยคเกี่ยวกับวันคริสต์มาส",
        "ยิ้มกว้างๆ ห้ามขำ 15 วินาที (อีกคนมีสิทธิ์แกล้งให้ขำ)",
        "บอกความฝันหรือสิ่งที่อยากได้มากที่สุดในปีหน้า",
        "ไฮไฟว์และพูดว่า 'พวกเราคือทีมสุดเจ๋ง!' 3 ครั้ง",
    ]
}

# การตั้งค่าสำหรับ Mode พิเศษ (Special Mode)
SPECIAL_CONFIG = {
    # บันได 5 อัน (จุดเริ่มต้น: จุดสิ้นสุด)
    "ladders": {
        11: 32,
        35: 67,
        19: 40,
        58: 73,
        78: 92
    },
    # งู 5 ตัว (หัวงู: หางงู)
    "snakes": {
        38: 21,
        88: 53,
        97: 26,
        55: 31,
        66: 45
    },
    # บังคับลูกเต๋า 15 รอบต่อคน แยกตาม Role
    # Male: 7, 11 to 32, 33, 38 to 21, 27, 29, 35 to 67, 71, 74, 79, 81, 87, 91, 96, 100
    # Female: 5, 10, 13, 19 to 40, 41, 44, 48, 54, 58 to 73, 75, 78 to 92, 95, 97 to 26, 32, 35 to 67     
    "rigged_dice": {
        "Male": [6, 4, 1, 5, 6, 2, 6, 4, 3, 5, 2, 6, 4, 5, 4],
        "Female": [4, 5, 3, 6, 1, 3, 4, 6, 4, 2, 3, 3, 2, 6, 3]
    },
    # บังคับคำสั่ง 15 รอบต่อคน แยกตาม Role
    "rigged_commands": {
        "Male": [
            "Male รอบ 1: นวดไหล่ให้คู่ของคุณ 1 นาที",
            "Male รอบ 2: แสดงมายากลโดยที่คู่ของคุณจับทริกไม่สำเร็จ",
            "Male รอบ 3: บอกว่าคิดถึงคู่ของคุณ 3 ครั้ง",
            "Male รอบ 4: ให้เวลา 1 นาที ทำยังไงก็ได้ให้อีกฝ่ายหัวเราะ โดยไม่สัมผัสตัว",
            "Male รอบ 5: ซิทอัพ 5 ครั้ง",
            "Male รอบ 6: ทายให้ถูกว่าอีกฝ่ายชอบสีอะไรที่สุด",
            "Male รอบ 7: ห้ามคราง 1 นาที (อีกฝ่ายจะแกล้งยังไงก็ได้)",
            "Male รอบ 8: เปย์อีกฝ่ายเพิ่ม $10 หลังจบเกม",
            "Male รอบ 9: กอดและสัมผัสอีกฝ่ายด้วยความรัก 1 นาที",
            "Male รอบ 10: ไซร้ซอกคออีกฝ่าย 1 นาที",
            "Male รอบ 11: ถอดกางเกง+กางเกงใน",
            "Male รอบ 12: นวด/จุ๊บหัวนม อีกฝ่าย 2 นาที",
            "Male รอบ 13: เล้าโลมให้อีกฝ่ายฟิน 3 นาที",
            "Male รอบ 14: เปย์อีกฝ่ายเพิ่ม $20 หลังจบเกม ถ้าคู่ของคุณยอมทำคำสั่งถัดไป",
            "Male รอบ 15: จ่ออวัยวะเพศชาย กับเพศหญิง สัมผัส สอดใส่เบาๆจนสุด ค้างไว้ 5 วินาที'"
        ],
        "Female": [
            "Female รอบ 1: ชมคู่ของคุณ 3 เรื่อง",
            "Female รอบ 2: ทำท่ากวางเรนเดียร์สุดน่ารัก 10 วินาที",
            "Female รอบ 3: สบตายิ้มหวานกับคู่ของคุณ 30 วินาที",
            "Female รอบ 4: ถ่ายรูปคู่น่ารักๆ และส่งให้กัน",
            "Female รอบ 5: นวดต้นขาให้คู่ของคุณ 1 นาที",
            "Female รอบ 6: ทายให้ถูกว่าอีกฝ่ายชอบสัตว์ชนิดใดที่สุด",
            "Female รอบ 7: ร้องเพลง 1 นาที",
            "Female รอบ 8: หอมแก้มคู่ของคุณซ้ายทีขวาที",
            "Female รอบ 9: ถอดเสื้อ+เสื้อใน(ถ้ามี)",
            "Female รอบ 10: จุ๊บคู่ของคุณเบาๆแบบ Puppy love 3 ครั้ง",
            "Female รอบ 11: จูบให้อีกฝ่ายเคลิ้ม 1 นาที",
            "Female รอบ 12: บอกรักอีกฝ่ายแบบหวานๆ",
            "Female รอบ 13: ถอดพร้อมขึ้นคร่อมคู่ของคุณแบบอวัยวะเพศสัมผัสกันภายนอก ถูไถโดยไม่สอดใส่ 2 นาที",
            "Female รอบ 14: ทำตัว Sexy อ่อยเต้มที่ พร้อมพูดว่า ที่รัก ตอนนี้อยากมี Sex ด้วยสุดๆเลย",
            "Female รอบ 15: 69 กับคู่ของคุณ 3 นาที"
        ]
    }
}

# ==============================================================================
# 2. ฟังก์ชันโหลดรูปจากโฟลเดอร์ Icon/ และ Theme/ (รองรับ .jpg, .jpeg, .png, .webp)
# ==============================================================================
SUPPORTED_IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")

def detect_mime_type(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".png":
        return "image/png"
    if ext == ".webp":
        return "image/webp"
    return "image/jpeg"

def load_icons_from_folder(folder: str = "Icon") -> dict:
    icons = {}
    if os.path.exists(folder):
        for f in sorted(os.listdir(folder)):
            if f.lower().endswith(SUPPORTED_IMAGE_EXTS):
                path = os.path.join(folder, f)
                with open(path, "rb") as img_file:
                    b64 = base64.b64encode(img_file.read()).decode("utf-8")
                    mime = detect_mime_type(f)
                    name = os.path.splitext(f)[0]
                    icons[name] = {
                        "filename": f,
                        "src": f"data:{mime};base64,{b64}"
                    }
    return icons

def load_theme_backgrounds(folder: str = "Theme") -> dict:
    themes = {}
    if os.path.exists(folder):
        for f in sorted(os.listdir(folder)):
            if f.lower().endswith(SUPPORTED_IMAGE_EXTS):
                path = os.path.join(folder, f)
                key = os.path.splitext(f)[0].lower()
                with open(path, "rb") as img_file:
                    b64 = base64.b64encode(img_file.read()).decode("utf-8")
                    mime = detect_mime_type(f)
                    themes[key] = f"data:{mime};base64,{b64}"
    return themes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
loaded_icons = load_icons_from_folder(os.path.join(BASE_DIR, "Icon"))
loaded_themes = load_theme_backgrounds(os.path.join(BASE_DIR, "Theme"))

# ==============================================================================
# 3. เตรียมข้อมูลส่งให้ HTML/JS Canvas
# ==============================================================================
config_payload = {
    "rules": GAME_RULES,
    "tierCommands": TIER_COMMANDS,
    "special": SPECIAL_CONFIG,
    "icons": loaded_icons,
    "themeBg": loaded_themes,
}
config_json = json.dumps(config_payload, ensure_ascii=False)

# ซ่อน Padding ของ Streamlit เพื่อความสวยงามเต็มจอ
st.markdown("""
    <style>
        .block-container { padding: 0rem !important; max-width: 100% !important; }
        header, footer { visibility: hidden; }
        iframe { border: none; width: 100%; height: 98vh; }
    </style>
""", unsafe_allow_html=True)

# ==============================================================================
# 4. โค้ด Frontend (HTML + CSS 2.5D + SVG Board + JS Animation)
# ==============================================================================
html_code = f"""
<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@400;600;700&family=Kanit:wght@400;600;700&display=swap');

  * {{
    box-sizing: border-box;
    user-select: none;
  }}

  body {{
    margin: 0;
    padding: 0;
    font-family: 'Kanit', 'Fredoka', sans-serif;
    overflow: hidden;
    background: #0f2b1e;
    color: #fff;
  }}

  /* --- พื้นหลังหน้าแรก Christmas Theme --- */
  #home-screen {{
    width: 100vw;
    height: 98vh;
    background: radial-gradient(circle at 50% 20%, #1e5631 0%, #0d2b1d 55%, #071911 100%);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    position: relative;
    overflow: hidden;
  }}

  .falling-item {{
    position: absolute;
    top: -45px;
    color: rgba(255, 255, 255, 0.85);
    animation: fall linear infinite;
    pointer-events: none;
    z-index: 1;
    filter: drop-shadow(0 4px 6px rgba(0, 0, 0, 0.35));
  }}

  @keyframes fall {{
    0% {{
      transform: translateY(-45px) rotate(0deg);
      opacity: 0.95;
    }}
    100% {{
      transform: translateY(105vh) rotate(360deg);
      opacity: 0.85;
    }}
  }}

  .home-card {{
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(12px);
    border: 2px solid rgba(255, 215, 0, 0.5);
    border-radius: 24px;
    padding: 26px 34px;
    width: 92%;
    max-width: 900px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
    z-index: 2;
  }}

  .game-title {{
    text-align: center;
    font-size: 2.3rem;
    font-weight: 700;
    color: #ffd700;
    text-shadow: 0 4px 10px rgba(214, 40, 40, 0.8);
    margin: 0 0 18px 0;
  }}

  .player-setup-row {{
    display: grid;
    grid-template-columns: 1.5fr 1fr auto 54px;
    gap: 12px;
    align-items: center;
    margin-bottom: 12px;
    background: rgba(0, 0, 0, 0.25);
    padding: 10px 14px;
    border-radius: 14px;
  }}

  .player-setup-row input,
  .player-setup-row select {{
    padding: 8px 12px;
    border-radius: 10px;
    border: 1px solid #ffd700;
    background: #fff;
    color: #222;
    font-size: 0.98rem;
    font-family: 'Kanit', sans-serif;
  }}

  .btn-gallery {{
    padding: 8px 10px;
    border-radius: 10px;
    border: 1px solid #ffd700;
    background: rgba(255, 215, 0, 0.2);
    color: #ffd700;
    font-weight: 700;
    cursor: pointer;
    font-family: 'Kanit', sans-serif;
    white-space: nowrap;
  }}

  .icon-preview {{
    width: 50px;
    height: 50px;
    border-radius: 12px;
    border: 2px solid #ffd700;
    background: rgba(255, 255, 255, 0.92);
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    font-size: 1.6rem;
    color: #111;
  }}

  .icon-preview img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
  }}

  .rules-box {{
    background: rgba(255, 255, 255, 0.12);
    border-left: 5px solid #e63946;
    border-radius: 12px;
    padding: 14px 20px;
    margin-top: 16px;
  }}

  .rules-box h3 {{
    margin: 0 0 8px 0;
    color: #ffd700;
  }}

  .rules-box ul {{
    margin: 0;
    padding-left: 18px;
    line-height: 1.7;
    font-size: 0.95rem;
  }}

  /* ปุ่ม Play และ Play2 ซ่อน */
  .play-area {{
    position: absolute;
    bottom: 26px;
    right: 34px;
    z-index: 5;
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 6px;
  }}

  #btn-play {{
    background: linear-gradient(135deg, #e63946, #b5171e);
    color: #fff;
    border: 3px solid #ffd700;
    border-radius: 50px;
    padding: 14px 38px;
    font-size: 1.4rem;
    font-weight: 700;
    cursor: pointer;
    box-shadow: 0 8px 0 #7a0e13, 0 12px 24px rgba(0, 0, 0, 0.5);
    transition: transform 0.1s;
  }}

  #btn-play:active {{
    transform: translateY(4px);
    box-shadow: 0 4px 0 #7a0e13;
  }}

  /* ปุ่ม Play2 กลืนกับพื้นหลัง */
  #btn-play2 {{
    background: transparent;
    color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.04);
    border-radius: 8px;
    width: 34px;
    height: 22px;
    font-size: 0.65rem;
    cursor: pointer;
    transition: color 0.3s, background 0.3s;
  }}

  #btn-play2:hover {{
    color: rgba(255, 215, 0, 0.55);
    background: rgba(255, 255, 255, 0.08);
  }}

  /* Modal เลือกรูป Icon แบบ Gallery */
  #gallery-modal {{
    display: none;
    position: fixed;
    inset: 0;
    z-index: 70;
    background: rgba(0, 0, 0, 0.72);
    backdrop-filter: blur(5px);
    align-items: center;
    justify-content: center;
  }}

  .gallery-card {{
    width: 90%;
    max-width: 620px;
    max-height: 76vh;
    overflow-y: auto;
    background: #142c21;
    border: 3px solid #ffd700;
    border-radius: 22px;
    padding: 22px;
  }}

  .gallery-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(115px, 1fr));
    gap: 12px;
    margin-top: 14px;
  }}

  .gallery-item {{
    background: rgba(255, 255, 255, 0.1);
    border: 2px solid transparent;
    border-radius: 14px;
    padding: 8px;
    text-align: center;
    cursor: pointer;
  }}

  .gallery-item:hover {{
    border-color: #ffd700;
  }}

  .gallery-item img {{
    width: 72px;
    height: 72px;
    object-fit: cover;
    border-radius: 10px;
  }}

  .gallery-item div {{
    font-size: 0.78rem;
    margin-top: 6px;
    word-break: break-all;
  }}

  /* --- หน้าเล่นเกม --- */
  #game-screen {{
    display: none;
    width: 100vw;
    height: 98vh;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    padding: 10px 18px;
    position: relative;
    overflow: hidden;
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
  }}

  #game-screen::before {{
    content: "";
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.25);
    pointer-events: none;
    z-index: 0;
  }}

  .hud-bar,
  .board-wrapper {{
    position: relative;
    z-index: 2;
  }}

  .hud-bar {{
    width: 100%;
    max-width: 960px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(0, 0, 0, 0.45);
    backdrop-filter: blur(8px);
    padding: 8px 20px;
    border-radius: 18px;
    border: 2px solid rgba(255, 215, 0, 0.45);
    margin-bottom: 10px;
  }}

  .board-footer-note {{
    margin-top: 22px;
    padding: 8px 18px;
    display: inline-block;
    font-size: clamp(1rem, 1.4vw, 1.3rem);
    font-weight: 600;
    line-height: 1.3;
    text-align: center;
    color: #fff3c4;
    background: rgba(0, 0, 0, 0.55);
    border: 1px solid rgba(255, 215, 0, 0.35);
    border-radius: 999px;
    backdrop-filter: blur(6px);
    text-shadow: 0 2px 6px rgba(0, 0, 0, 0.8);
    pointer-events: none;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}

  .player-hud {{
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px 14px;
    border-radius: 12px;
    transition: all 0.25s;
  }}

  .player-hud.active {{
    background: rgba(255, 215, 0, 0.25);
    box-shadow: 0 0 15px rgba(255, 215, 0, 0.7);
    border: 2px solid #ffd700;
  }}

  .turn-badge {{
    font-size: 1.3rem;
    animation: pulse 1s infinite alternate;
    display: none;
  }}

  .player-hud.active .turn-badge {{
    display: inline-block;
  }}

  @keyframes pulse {{
    from {{ transform: scale(1); }}
    to {{ transform: scale(1.25); }}
  }}

  .hud-money {{
    color: #4ade80;
    font-weight: 700;
    font-size: 1.25rem;
  }}

  /* ลูกเต๋า 6 หน้า */
  .dice-box {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
  }}

  #dice-btn {{
    width: 64px;
    height: 64px;
    background: #fff;
    color: #111;
    border-radius: 14px;
    border: 3px solid #ffd700;
    font-size: 2.2rem;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 6px 0 #cbd5e1, 0 8px 16px rgba(0, 0, 0, 0.4);
    transition: transform 0.1s;
  }}

  #dice-btn:disabled {{
    opacity: 0.55;
    cursor: not-allowed;
  }}

  .rolling {{
    animation: diceRoll 0.12s infinite;
  }}

  @keyframes diceRoll {{
    0% {{ transform: rotate(0deg) scale(1.08); }}
    50% {{ transform: rotate(18deg) scale(0.95); }}
    100% {{ transform: rotate(-18deg) scale(1.08); }}
  }}

  /* กระดาน 2.5D */
  .board-wrapper {{
    position: relative;
    width: 610px;
    height: 610px;
    max-width: 92vw;
    max-height: 78vh;
    perspective: 900px;
  }}

  #board {{
    width: 100%;
    height: 100%;
    display: grid;
    grid-template-columns: repeat(10, 1fr);
    grid-template-rows: repeat(10, 1fr);
    gap: 3px;
    padding: 8px;
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.22);
    border: 4px solid #ffd700;
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.55);
    transform: rotateX(10deg);
    position: relative;
  }}

  .cell {{
    position: relative;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.25rem;
    font-weight: 700;
    color: rgba(255, 255, 255, 0.78);
    box-shadow: inset 0 -3px 0 rgba(0, 0, 0, 0.22), 0 2px 4px rgba(0, 0, 0, 0.2);
  }}

  .cell:nth-child(even) {{
    background: rgba(255, 255, 255, 0.22);
  }}

  .cell:nth-child(odd) {{
    background: rgba(0, 0, 0, 0.18);
  }}

  .cell.finish {{
    background: linear-gradient(135deg, #facc15, #ea580c) !important;
    color: #fff;
  }}

  .cell.start {{
    background: linear-gradient(135deg, #22c55e, #15803d) !important;
    color: #fff;
  }}

  .cell-num {{
    position: absolute;
    top: 2px;
    right: 5px;
    font-size: 0.68rem;
    font-weight: 600;
    color: rgba(255, 255, 255, 0.92);
  }}

  /* SVG บันไดและงู */
  #svg-overlay {{
    position: absolute;
    top: 8px;
    left: 8px;
    width: calc(100% - 16px);
    height: calc(100% - 16px);
    pointer-events: none;
    z-index: 4;
  }}

  /* ตัวหมาก Player */
  .token {{
    position: absolute;
    width: 42px;
    height: 42px;
    z-index: 10;
    border-radius: 50%;
    border: 3px solid #fff;
    box-shadow: 0 8px 16px rgba(0, 0, 0, 0.55);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.4rem;
    background: #fff;
    overflow: hidden;
    transition: left 0.24s ease-out, top 0.24s ease-out, transform 0.22s ease;
    pointer-events: none;
  }}

  .token img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
  }}

  .token.lifted {{
    transform: translateY(-18px) scale(1.22);
    box-shadow: 0 22px 24px rgba(0, 0, 0, 0.45);
  }}

  /* Modal คำสั่ง Zoom-in */
  #command-modal {{
    display: none;
    position: fixed;
    inset: 0;
    z-index: 50;
    background: rgba(0, 0, 0, 0.65);
    backdrop-filter: blur(5px);
    align-items: center;
    justify-content: center;
  }}

  .command-card {{
    width: 90%;
    max-width: 480px;
    min-height: 260px;
    background: linear-gradient(145deg, #fffbeb, #fef3c7);
    color: #1f2937;
    border: 5px solid #e63946;
    border-radius: 26px;
    padding: 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.6);
    animation: zoomIn 0.3s cubic-bezier(0.18, 0.89, 0.32, 1.28);
  }}

  @keyframes zoomIn {{
    from {{ transform: scale(0.2); opacity: 0; }}
    to {{ transform: scale(1); opacity: 1; }}
  }}

  .cmd-meta {{
    font-size: 0.9rem;
    color: #b91c1c;
    font-weight: 700;
    text-align: center;
  }}

  .cmd-text {{
    font-size: 1.45rem;
    font-weight: 700;
    text-align: center;
    margin: 22px 0;
    line-height: 1.5;
  }}

  .cmd-actions {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}

  .btn-do,
  .btn-dont {{
    border: none;
    border-radius: 14px;
    padding: 10px 24px;
    font-size: 1.1rem;
    font-weight: 700;
    cursor: pointer;
    font-family: 'Kanit', sans-serif;
    color: #fff;
  }}

  .btn-do {{
    background: #16a34a;
    box-shadow: 0 4px 0 #14532d;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}

  .btn-do .do-amount {{
    background: rgba(255, 255, 255, 0.92);
    color: #111827;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 0.98rem;
    font-weight: 800;
    line-height: 1.2;
  }}

  .btn-do .do-currency {{
    font-size: 0.78em;
    font-weight: 700;
    opacity: 0.85;
    margin-right: 1px;
  }}

  .btn-dont {{
    background: #dc2626;
    box-shadow: 0 4px 0 #7f1d1d;
  }}

  /* Summary Modal */
  #summary-screen {{
    display: none;
    position: fixed;
    inset: 0;
    z-index: 60;
    background: radial-gradient(circle, #1e5631 0%, #071911 100%);
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }}

  .summary-card {{
    background: rgba(255, 255, 255, 0.12);
    border: 4px solid #ffd700;
    border-radius: 26px;
    padding: 36px 46px;
    text-align: center;
    max-width: 560px;
    width: 92%;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
  }}

  .summary-row {{
    font-size: 1.35rem;
    margin: 12px 0;
  }}

  .gift-box {{
    margin-top: 20px;
    padding: 16px;
    border-radius: 16px;
    background: linear-gradient(135deg, #e63946, #b5171e);
    font-size: 1.45rem;
    font-weight: 700;
    border: 2px solid #ffd700;
  }}
</style>
</head>
<body>

<!-- 1. หน้าแรก -->
<div id="home-screen">
  <div class="home-card">
    <h1 class="game-title">🎄 Couple Gift Snakes and Ladders 🎁</h1>

    <div class="player-setup-row">
      <input id="p1-name" type="text" value="Player 1" placeholder="ชื่อ Player 1">
      <select id="p1-role">
        <option value="Male" selected>Male</option>
        <option value="Female">Female</option>
      </select>
      <input type="hidden" id="p1-icon" value="">
      <button type="button" class="btn-gallery" onclick="openGallery(1)">🖼 Icon</button>
      <div id="p1-preview" class="icon-preview"></div>
    </div>

    <div class="player-setup-row">
      <input id="p2-name" type="text" value="Player 2" placeholder="ชื่อ Player 2">
      <select id="p2-role">
        <option value="Female" selected>Female</option>
        <option value="Male">Male</option>
      </select>
      <input type="hidden" id="p2-icon" value="">
      <button type="button" class="btn-gallery" onclick="openGallery(2)">🖼 Icon</button>
      <div id="p2-preview" class="icon-preview"></div>
    </div>

    <div class="rules-box">
      <h3>📜 Rules</h3>
      <ul id="rules-list"></ul>
    </div>
  </div>

  <div class="play-area">
    <button id="btn-play" onclick="startGame('normal')">▶ PLAY</button>
    <button id="btn-play2" onclick="startGame('special')" title="">★</button>
  </div>
</div>

<!-- Modal Gallery เลือกรูป Icon -->
<div id="gallery-modal" onclick="if(event.target===this) closeGallery()">
  <div class="gallery-card">
    <div style="display:flex; justify-content:space-between; align-items:center;">
      <h3 style="margin:0; color:#ffd700;">เลือก Icon ของผู้เล่น</h3>
      <button type="button" onclick="closeGallery()" style="border:none; border-radius:8px; padding:6px 12px; cursor:pointer; font-weight:700;">ปิด</button>
    </div>
    <div id="gallery-grid" class="gallery-grid"></div>
  </div>
</div>

<!-- 2. หน้าเล่นเกม -->
<div id="game-screen">
  <div class="hud-bar">
    <div id="hud-p1" class="player-hud active">
      <span class="turn-badge">🎲</span>
      <div>
        <div id="hud-p1-name" style="font-weight:700;">Player 1</div>
        <div id="hud-p1-money" class="hud-money">$0</div>
      </div>
    </div>

    <div class="dice-box">
      <button id="dice-btn" onclick="rollDice()">🎲</button>
      <div id="theme-label" style="font-size:0.8rem; color:#ffd700;">Christmas</div>
    </div>

    <div id="hud-p2" class="player-hud">
      <div style="text-align:right;">
        <div id="hud-p2-name" style="font-weight:700;">Player 2</div>
        <div id="hud-p2-money" class="hud-money">$0</div>
      </div>
      <span class="turn-badge">🎲</span>
    </div>
  </div>

  <div class="board-wrapper">
    <div id="board">
      <svg id="svg-overlay" viewBox="0 0 1000 1000"></svg>
    </div>
    <div id="token-p1" class="token"></div>
    <div id="token-p2" class="token"></div>
  </div>
  <div id="board-footer-note" class="board-footer-note">กิจกรรมที่ต้องทำร่วมกัน หากฝ่ายไหนปฏิเสธ: -$50 หลังจบเกม.</div>
</div>

<!-- 3. Modal คำสั่ง Zoom-in -->
<div id="command-modal">
  <div class="command-card">
    <div class="cmd-meta" id="cmd-meta">Tier 1</div>
    <div class="cmd-text" id="cmd-text">...</div>
    <div class="cmd-actions">
      <button class="btn-do" onclick="resolveCommand(true)">✅ Do</button>
      <button class="btn-dont" onclick="resolveCommand(false)">❌ Don't</button>
    </div>
  </div>
</div>

<!-- 4. หน้าจอ Summary -->
<div id="summary-screen">
  <div class="summary-card">
    <h1 style="color:#ffd700; margin-top:0;">🎉 Game Summary 🎉</h1>
    <div class="summary-row" id="sum-winner" style="color:#4ade80; font-weight:700;"></div>
    <div class="summary-row" id="sum-Female"></div>
    <div class="summary-row" id="sum-Male"></div>
    <div class="gift-box" id="sum-gift"></div>
    <button style="margin-top:24px; padding:12px 28px; border-radius:30px; border:none; background:#ffd700; font-size:1.1rem; font-weight:700; cursor:pointer;" onclick="location.reload()">🔄 เล่นใหม่อีกครั้ง</button>
  </div>
</div>

<script>
const CFG = {config_json};
const DICE_FACES = ["", "⚀", "⚁", "⚂", "⚃", "⚄", "⚅"];

const THEME_CONFIG = {{
  christmas: {{
    label: "🎄 Christmas Day",
    items: ["❄", "🎄", "🎁"],
    gradient: "linear-gradient(135deg, #1b4332 0%, #2d6a4f 50%, #7f1d1d 100%)"
  }},
  valentine: {{
    label: "💖 Valentine Day",
    items: ["🍫", "💝", "🌹"],
    gradient: "linear-gradient(135deg, #831843 0%, #be185d 50%, #f472b6 100%)"
  }},
  birthday: {{
    label: "🎂 Birthday",
    items: ["🎂", "🎈", "✨"],
    gradient: "linear-gradient(135deg, #1e3a8a 0%, #7e22ce 50%, #f59e0b 100%)"
  }},
  anniversary: {{
    label: "💍 Anniversary Day",
    items: ["🥂", "✨", "💐"],
    gradient: "linear-gradient(135deg, #3b0764 0%, #6b21a8 50%, #b45309 100%)"
  }}
}};

let activeGalleryPlayer = 1;

let state = {{
  mode: "normal",
  theme: "christmas",
  players: [],
  turn: 0,
  totalTurns: 0,
  ladders: {{}},
  snakes: {{}},
  usedCommands: new Set(),
  lastMove: {{ start: 1, end: 1, dice: 0 }},
  busy: false
}};

function spawnFallingItems(container, items, count = 32) {{
  container.querySelectorAll(".falling-item").forEach(el => el.remove());
  for (let i = 0; i < count; i++) {{
    const item = document.createElement("div");
    item.className = "falling-item";
    item.textContent = items[i % items.length];
    item.style.left = (Math.random() * 100) + "vw";
    item.style.fontSize = (14 + Math.random() * 16) + "px";
    item.style.animationDuration = (4 + Math.random() * 6) + "s";
    item.style.animationDelay = (Math.random() * 5) + "s";
    container.appendChild(item);
  }}
}}

// สร้างของหล่นหน้าแรก
spawnFallingItems(document.getElementById("home-screen"), THEME_CONFIG.christmas.items, 35);

// โหลดกติกา 5 ข้อ
const rulesUl = document.getElementById("rules-list");
CFG.rules.forEach(r => {{
  const li = document.createElement("li");
  li.textContent = r;
  rulesUl.appendChild(li);
}});

// โหลด Icon จากโฟลเดอร์ Icon/ (หรือ Emoji สำรอง)
function populateIconSelects() {{
  const s1 = document.getElementById("p1-icon");
  const s2 = document.getElementById("p2-icon");
  const keys = Object.keys(CFG.icons);

  if (keys.length > 0) {{
    s1.value = "img:" + keys[0];
    s2.value = "img:" + (keys[1] || keys[0]);
  }} else {{
    s1.value = "emoji:🎅";
    s2.value = "emoji:🦌";
  }}
  syncPreview(1);
  syncPreview(2);
}}

function syncPreview(playerIdx) {{
  const val = document.getElementById(`p${{playerIdx}}-icon`).value;
  const box = document.getElementById(`p${{playerIdx}}-preview`);
  if (val.startsWith("img:")) {{
    const key = val.slice(4);
    const info = CFG.icons[key];
    box.innerHTML = `<img src="${{info.src}}" alt="${{info.filename}}" title="${{info.filename}}" />`;
  }} else {{
    box.textContent = val.slice(6);
  }}
}}

function openGallery(playerIdx) {{
  activeGalleryPlayer = playerIdx;
  const grid = document.getElementById("gallery-grid");
  grid.innerHTML = "";
  const keys = Object.keys(CFG.icons);
  if (keys.length > 0) {{
    keys.forEach(k => {{
      const info = CFG.icons[k];
      const div = document.createElement("div");
      div.className = "gallery-item";
      div.innerHTML = `<img src="${{info.src}}" /><div>${{info.filename}}</div>`;
      div.onclick = () => {{
        const iconInput = document.getElementById(`p${{activeGalleryPlayer}}-icon`);
        iconInput.value = "img:" + k;
        iconInput.dispatchEvent(new Event("change"));
        syncPreview(activeGalleryPlayer);
        closeGallery();
      }};
      grid.appendChild(div);
    }});
  }} else {{
    grid.innerHTML = "<div style='grid-column:1/-1;'>ไม่พบไฟล์รูปในโฟลเดอร์ Icon/ (กำลังใช้ Emoji สำรอง)</div>";
  }}
  document.getElementById("gallery-modal").style.display = "flex";
}}

function closeGallery() {{
  document.getElementById("gallery-modal").style.display = "none";
}}

populateIconSelects();

function buildSvgThemePattern(themeKey) {{
  const items = THEME_CONFIG[themeKey].items;
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='360' height='360'>
    <text x='36' y='86' font-size='44' opacity='0.22'>${{items[0]}}</text>
    <text x='215' y='118' font-size='52' opacity='0.20'>${{items[1]}}</text>
    <text x='120' y='230' font-size='48' opacity='0.18'>${{items[2]}}</text>
    <text x='265' y='315' font-size='42' opacity='0.20'>${{items[0]}}</text>
  </svg>`;
  return `url("data:image/svg+xml,${{encodeURIComponent(svg)}}"), ${{THEME_CONFIG[themeKey].gradient}}`;
}}

function applyThemeBackground(themeKey) {{
  const gameScreen = document.getElementById("game-screen");
  const customBg = CFG.themeBg[themeKey];
  if (customBg) {{
    gameScreen.style.backgroundImage = `url("${{customBg}}")`;
  }} else {{
    gameScreen.style.backgroundImage = buildSvgThemePattern(themeKey);
  }}
  document.getElementById("theme-label").textContent = THEME_CONFIG[themeKey].label;
  spawnFallingItems(gameScreen, THEME_CONFIG[themeKey].items, 30);
}}

function startGame(mode) {{
  state.mode = mode;
  state.turn = 0;
  state.totalTurns = 0;
  state.usedCommands.clear();
  state.busy = false;

  const p1IconVal = document.getElementById("p1-icon").value;
  const p2IconVal = document.getElementById("p2-icon").value;

  state.players = [
    {{
      name: document.getElementById("p1-name").value || "Player 1",
      role: document.getElementById("p1-role").value,
      icon: p1IconVal,
      pos: 1,
      money: 0,
      turns: 0
    }},
    {{
      name: document.getElementById("p2-name").value || "Player 2",
      role: document.getElementById("p2-role").value,
      icon: p2IconVal,
      pos: 1,
      money: 0,
      turns: 0
    }}
  ];

  const themes = ["christmas", "valentine", "birthday", "anniversary"];
  state.theme = (mode === "special")
    ? "christmas"
    : themes[Math.floor(Math.random() * themes.length)];

  if (mode === "special") {{
    state.ladders = {{ ...CFG.special.ladders }};
    state.snakes  = {{ ...CFG.special.snakes }};
  }} else {{
    generateRandomSnakesAndLadders();
  }}

  renderTokenIcon("token-p1", state.players[0].icon);
  renderTokenIcon("token-p2", state.players[1].icon);
  document.getElementById("home-screen").style.display = "none";
  document.getElementById("game-screen").style.display = "flex";
  applyThemeBackground(state.theme);

  buildBoard();
  updateHUD();
  drawSVGOverlay();
  placeToken(0, 1, false);
  placeToken(1, 1, false);
}}

function renderTokenIcon(elId, iconVal) {{
  const el = document.getElementById(elId);
  if (iconVal.startsWith("img:")) {{
    const key = iconVal.slice(4);
    el.innerHTML = `<img src="${{CFG.icons[key].src}}" />`;
  }} else {{
    el.textContent = iconVal.slice(6);
  }}
}}

function generateRandomSnakesAndLadders() {{
  state.ladders = {{}};
  state.snakes = {{}};
  const used = new Set([1, 100]);
  while (Object.keys(state.ladders).length < 5) {{
    const start = 3 + Math.floor(Math.random() * 65);
    const end = start + 12 + Math.floor(Math.random() * 25);
    if (end < 99 && !used.has(start) && !used.has(end)) {{
      state.ladders[start] = end;
      used.add(start);
      used.add(end);
    }}
  }}
  while (Object.keys(state.snakes).length < 5) {{
    const head = 25 + Math.floor(Math.random() * 72);
    const tail = head - (12 + Math.floor(Math.random() * 25));
    if (tail > 2 && !used.has(head) && !used.has(tail)) {{
      state.snakes[head] = tail;
      used.add(head);
      used.add(tail);
    }}
  }}
}}

function getCellRowCol(num) {{
  const idx = num - 1;
  const rowFromBottom = Math.floor(idx / 10);
  const row = 9 - rowFromBottom;
  const col = (rowFromBottom % 2 === 0) ? (idx % 10) : (9 - (idx % 10));
  return {{ row, col }};
}}

function buildBoard() {{
  const board = document.getElementById("board");
  const svg = document.getElementById("svg-overlay");
  board.innerHTML = "";
  board.appendChild(svg);

  for (let r = 0; r < 10; r++) {{
    for (let c = 0; c < 10; c++) {{
      const rowFromBottom = 9 - r;
      const num = (rowFromBottom % 2 === 0)
        ? (rowFromBottom * 10 + c + 1)
        : (rowFromBottom * 10 + (9 - c) + 1);
      const cell = document.createElement("div");
      cell.className = "cell" + (num === 100 ? " finish" : num === 1 ? " start" : "");
      cell.innerHTML = `<span class="cell-num">${{num}}</span><span>${{num === 100 ? "🏁" : "?"}}</span>`;
      board.appendChild(cell);
    }}
  }}
}}

function drawSVGOverlay() {{
  const svg = document.getElementById("svg-overlay");
  svg.innerHTML = "";
  const center = (num) => {{
    const {{ row, col }} = getCellRowCol(num);
    return {{ x: col * 100 + 50, y: row * 100 + 50 }};
  }};

  for (const [s, e] of Object.entries(state.ladders)) {{
    const p1 = center(Number(s));
    const p2 = center(Number(e));
    const dx = p2.x - p1.x;
    const dy = p2.y - p1.y;
    const len = Math.hypot(dx, dy);
    const nx = (-dy / len) * 14;
    const ny = (dx / len) * 14;

    const line = (x1, y1, x2, y2, w, color) =>
      `<line x1="${{x1}}" y1="${{y1}}" x2="${{x2}}" y2="${{y2}}" stroke="${{color}}" stroke-width="${{w}}" stroke-linecap="round"/>`;

    svg.innerHTML += line(p1.x + nx, p1.y + ny, p2.x + nx, p2.y + ny, 9, "#facc15");
    svg.innerHTML += line(p1.x - nx, p1.y - ny, p2.x - nx, p2.y - ny, 9, "#facc15");
    const steps = Math.max(4, Math.floor(len / 55));
    for (let i = 1; i < steps; i++) {{
      const t = i / steps;
      const rx = p1.x + dx * t;
      const ry = p1.y + dy * t;
      svg.innerHTML += line(rx + nx, ry + ny, rx - nx, ry - ny, 6, "#fde047");
    }}
  }}

  for (const [h, t] of Object.entries(state.snakes)) {{
    const p1 = center(Number(h));
    const p2 = center(Number(t));
    const cx = (p1.x + p2.x) / 2 + (p1.y > p2.y ? 70 : -70);
    const cy = (p1.y + p2.y) / 2;
    svg.innerHTML += `<path d="M ${{p1.x}} ${{p1.y}} Q ${{cx}} ${{cy}}, ${{p2.x}} ${{p2.y}}" fill="none" stroke="#ef4444" stroke-width="18" stroke-linecap="round" opacity="0.88"/>`;
    svg.innerHTML += `<circle cx="${{p1.x}}" cy="${{p1.y}}" r="18" fill="#b91c1c" stroke="#fff" stroke-width="3"/>`;
    svg.innerHTML += `<circle cx="${{p1.x - 6}}" cy="${{p1.y - 5}}" r="4" fill="#fff"/>`;
    svg.innerHTML += `<circle cx="${{p1.x + 6}}" cy="${{p1.y - 5}}" r="4" fill="#fff"/>`;
  }}
}}

function placeToken(playerIdx, num, lift) {{
  const {{ row, col }} = getCellRowCol(num);
  const el = document.getElementById(playerIdx === 0 ? "token-p1" : "token-p2");
  const board = document.getElementById("board");
  const rect = board.getBoundingClientRect();
  const wrapRect = board.parentElement.getBoundingClientRect();
  const cw = (rect.width - 16) / 10;
  const ch = (rect.height - 16) / 10;
  const offset = playerIdx === 0 ? -8 : 8;
  el.style.left = (rect.left - wrapRect.left + 8 + col * cw + cw / 2 - 21 + offset) + "px";
  el.style.top  = (rect.top - wrapRect.top + 8 + row * ch + ch / 2 - 21) + "px";
  if (lift) el.classList.add("lifted");
  else el.classList.remove("lifted");
}}

function updateHUD() {{
  document.getElementById("hud-p1-name").textContent = `${{state.players[0].name}} (${{state.players[0].role}})`;
  document.getElementById("hud-p2-name").textContent = `${{state.players[1].name}} (${{state.players[1].role}})`;
  document.getElementById("hud-p1-money").textContent = `$${{state.players[0].money}}`;
  document.getElementById("hud-p2-money").textContent = `$${{state.players[1].money}}`;
  document.getElementById("hud-p1").classList.toggle("active", state.turn === 0);
  document.getElementById("hud-p2").classList.toggle("active", state.turn === 1);
}}

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function rollDice() {{
  if (state.busy) return;
  state.busy = true;
  const btn = document.getElementById("dice-btn");
  btn.disabled = true;
  btn.classList.add("rolling");

  const p = state.players[state.turn];
  let result = 1 + Math.floor(Math.random() * 6);
  if (state.mode === "special") {{
    const seq = CFG.special.rigged_dice[p.role] || [];
    if (p.turns < seq.length) result = seq[p.turns];
  }}

  for (let i = 0; i < 8; i++) {{
    btn.textContent = DICE_FACES[1 + Math.floor(Math.random() * 6)];
    await sleep(75);
  }}
  btn.classList.remove("rolling");
  btn.textContent = DICE_FACES[result];
  await sleep(300);

  const startPos = p.pos;
  let target = Math.min(100, startPos + result);

  for (let step = startPos + 1; step <= target; step++) {{
    placeToken(state.turn, step, true);
    await sleep(160);
    placeToken(state.turn, step, false);
    await sleep(110);
  }}
  p.pos = target;

  if (state.ladders[p.pos]) {{
    await sleep(250);
    p.pos = state.ladders[p.pos];
    placeToken(state.turn, p.pos, true);
    await sleep(420);
    placeToken(state.turn, p.pos, false);
  }} else if (state.snakes[p.pos]) {{
    await sleep(250);
    p.pos = state.snakes[p.pos];
    placeToken(state.turn, p.pos, true);
    await sleep(420);
    placeToken(state.turn, p.pos, false);
  }}

  state.lastMove = {{ start: startPos, end: p.pos, dice: result }};
  p.turns += 1;
  state.totalTurns += 1;

  if (p.pos >= 100) {{
    state.pendingFinishSummary = true; 
    showCommandModal(p);
    return;
  }}

  showCommandModal(p);
}}

function showCommandModal(p) {{
  let cmdText = "";
  let metaText = "";
  if (state.mode === "special") {{
    const list = CFG.special.rigged_commands[p.role] || [];
    cmdText = list[p.turns - 1] || "ฉลองคริสต์มาสด้วยกัน 1 อย่าง!";
    metaText = `${{p.name}}`;
  }} else {{
    let tierKey = "tier1";
    if (p.turns >= 5 && p.turns <= 8) tierKey = "tier2";
    else if (p.turns >= 9) tierKey = "tier3";
    const pool = CFG.tierCommands[tierKey].filter(c => !state.usedCommands.has(c));
    cmdText = pool.length > 0 ? pool[Math.floor(Math.random() * pool.length)] : "ทำท่าดีใจสุดขีด 5 วินาที!";
    state.usedCommands.add(cmdText);
    metaText = `${{tierKey.toUpperCase()}} • ${{p.name}} (${{p.role}})`;
  }}

const dist = Math.abs(state.lastMove.end - state.lastMove.start);
  const doReward = (p.role === "Male") ? dist * 1 : dist * 2;
  document.querySelector("#command-modal .btn-do").innerHTML =
    `✅ Do <span class="do-amount"><span class="do-currency">+$</span>${{doReward}}</span>`;

  document.getElementById("cmd-meta").textContent = metaText;
  document.getElementById("cmd-text").textContent = cmdText;
  document.getElementById("command-modal").style.display = "flex";
}}

function resolveCommand(isDo) {{
  const p = state.players[state.turn];
  const dist = Math.abs(state.lastMove.end - state.lastMove.start);
  let reward = 0;
  if (p.role === "Male") reward = isDo ? dist * 1 : 0;
  else reward = isDo ? dist * 2 : 0;
  p.money += reward;

  if (state.pendingFinishSummary) {{
    state.pendingFinishSummary = false;
    p.money += 50;
    document.getElementById("command-modal").style.display = "none";
    updateHUD();
    state.busy = false;
    showSummary(p);
    return;
  }}

  document.getElementById("command-modal").style.display = "none";
  state.turn = state.turn === 0 ? 1 : 0;
  updateHUD();
  document.getElementById("dice-btn").disabled = false;
  state.busy = false;
}}

function showSummary(winner) {{
  updateHUD();
  const Male = state.players.find(pl => pl.role === "Male") || state.players[0];
  const Female   = state.players.find(pl => pl.role === "Female")   || state.players[1];
  const diff  = Female.money - Male.money;

  document.getElementById("sum-winner").textContent = `🏆 ผู้ชนะเข้าเส้นชัย: ${{winner.name}} (+$50 Bonus!)`;
  document.getElementById("sum-Female").textContent    = `👦 Female (${{Female.name}}): $${{Female.money}}`;
  document.getElementById("sum-Male").textContent  = `👨 Male (${{Male.name}}): $${{Male.money}}`;
  document.getElementById("sum-gift").textContent   = `🎁 Male ต้องจ่ายค่าของขวัญให้ Female: $${{diff}}`;

  document.getElementById("game-screen").style.display = "none";
  document.getElementById("summary-screen").style.display = "flex";
}}

window.addEventListener("resize", () => {{
  if (document.getElementById("game-screen").style.display === "flex") {{
    placeToken(0, state.players[0].pos, false);
    placeToken(1, state.players[1].pos, false);
  }}
}});
</script>
</body>
</html>
"""

components.html(html_code, height=820, scrolling=False)