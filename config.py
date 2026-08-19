import os
from dotenv import load_dotenv

# تحميل المتغيرات من ملف .env
load_dotenv()

# قراءة التوكن من ملف .env
BOT_TOKEN = os.getenv("BOT_TOKEN") # أو TOKEN حسب الاسم اللي كاتبه جوه ملف .env
TOKEN = BOT_TOKEN

# --- الرولات والصلاحيات الخاصة بسيرفرك ---
STAFF_ROLE_IDS = [
    1539562488788680705, # مدير المودريتور
    1539562582040379392, # يكتم، يطرد، يغير اسامي، يدي رولز
    1539562267094417418, # يكتم، يغير نيمس
    1539561536518099024  # رول التيكت
]

# --- القنوات والكاتيجوري ---
TICKET_CATEGORY_ID = 1539561458000470036  # كاتيغوري التذاكر
RATINGS_CHANNEL_ID = 1539561729628049408
LOG_CHANNEL_ID = 1539616298001236048
WELCOME_CHANNEL_ID = 1539616454322823270
# --- إضافات أخرى ---
SERVER_LOGO_URL = "https://cdn.discordapp.com/attachments/1517619692498321481/1539609772750282852/f40z952.png?ex=6a86f0d6&is=6a859f56&hm=82fd34407ca3a13c68475c2a2f00a6456a1a2cab23976b6e952479e1b984ddb7&"