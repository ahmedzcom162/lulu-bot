import os, requests, datetime, time
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
from moviepy.editor import *

# (حرف1, اسم عربي1, اسم انجليزي1, حرف2, اسم عربي2, اسم انجليزي2)
VIDEOS = [
    ("أ", "أسد", "lion", "ب", "بطة", "duck"),
    ("ت", "تفاحة", "apple", "ث", "ثعلب", "fox"),
    ("ج", "جمل", "camel", "ح", "حصان", "horse"),
    ("خ", "خروف", "sheep", "د", "دب", "bear"),
    ("ذ", "ذرة", "corn", "ر", "أرنب", "rabbit"),
    ("ز", "زرافة", "giraffe", "س", "سمكة", "fish"),
    ("ش", "شمس", "sun", "ص", "صقر", "falcon"),
    ("ض", "ضفدع", "frog", "ط", "طيارة", "airplane"),
    ("ظ", "ظرف", "envelope", "ع", "عصفور", "bird"),
    ("غ", "غيمة", "cloud", "ف", "فراشة", "butterfly"),
    ("ق", "قمر", "moon", "ك", "كلب", "dog"),
    ("ل", "ليمون", "lemon", "م", "موز", "banana"),
    ("ن", "نجمة", "star", "هـ", "هلال", "crescent"),
    ("و", "وردة", "rose", "ي", "يد", "hand"),
]

idx = datetime.date.today().toordinal() % len(VIDEOS)
harf1, hayawan1, eng1, harf2, hayawan2, eng2 = VIDEOS[idx]
print(f"بعمل فيديو {idx+1} : {harf1} {hayawan1} و {harf2} {hayawan2}")

FONT = "Amiri-Bold.ttf"
if not os.path.exists(FONT):
    try:
        url = "https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Bold.ttf"
        r = requests.get(url, timeout=30)
        open(FONT, "wb").write(r.content)
        print("نزلنا الخط")
    except Exception as e:
        print(f"Font failed: {e}")

def make_fallback(name):
    img = Image.new("RGB", (1280, 720), (135, 206, 250))
    draw = ImageDraw.Draw(img)
    draw.ellipse([400, 200, 880, 600], fill=(255, 220, 100))
    img.save(name)

def get_image(name, eng_animal):
    for attempt in range(3):
        try:
            seed = int(time.time()) + attempt * 100
            url = f"https://image.pollinations.ai/prompt/cute%20cartoon%20{eng_animal}%20for%20kids%20pixar%20style%20bright%20colors%20big%20eyes?width=1280&height=720&seed={seed}&model=flux&nologo=true"
            print(f"بنزل {name} - {eng_animal} - محاولة {attempt+1}")
            r = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0"})
            if "image" not in r.headers.get("Content-Type", ""):
                continue
            open(name, "wb").write(r.content)
            test = Image.open(name)
            test.verify()
            print(f"تمام {name}")
            return
        except Exception as e:
            print(f"فشلت {name}: {e}")
            time.sleep(3)
    make_fallback(name)

def add_harf(image_path, harf, word, out_path):
    img = Image.open(image_path).convert("RGB")
    img = img.resize((1280, 720))
    draw = ImageDraw.Draw(img)
    # دايرة بيضا ورا الحرف عشان يبان
    draw.ellipse([440, 30, 840, 430], fill=(255,255,255), outline=(255,200,0), width=12)
    try:
        font_big = ImageFont.truetype(FONT, 300)
        font_word = ImageFont.truetype(FONT, 120)
    except:
        font_big = ImageFont.load_default()
        font_word = ImageFont.load_default()
    draw.text((640, 230), harf, fill=(255, 140, 0), font=font_big, anchor="mm", stroke_width=6, stroke_fill=(255,255,255))
    draw.text((640, 550), word, fill=(255,255,255), font=font_word, anchor="mm", stroke_width=4, stroke_fill=(0,0,0))
    img.save(out_path)

os.makedirs("output", exist_ok=True)

script = f"أهلا يا أصحابي الحلوين! أنا لولو! يلا نلعب في الغابة! بصوا بصوا! لقيت ايه؟ حرف {harf1}! {harf1} {hayawan1}! يلا نقول مع بعض .. {harf1} {hayawan1}! باي باي يا {harf1}! يلا نكمل .. بصوا! لقيت حرف {harf2}! {harf2} {hayawan2}! يلا نقول مع بعض .. {harf2} {hayawan2}! باي باي يا {harf2}! باي باي يا أصحابي الحلوين!"
tts = gTTS(text=script, lang='ar', slow=False)
tts.save("voice.mp3")
get_image("scene1.jpg", eng1)
get_image("scene2.jpg", eng2)
add_harf("scene1.jpg", harf1, f"{harf1} {hayawan1}", "final1.jpg")
add_harf("scene2.jpg", harf2, f"{harf2} {hayawan2}", "final2.jpg")
audio = AudioFileClip("voice.mp3")
clip1 = ImageClip("final1.jpg").set_duration(audio.duration/2)
clip2 = ImageClip("final2.jpg").set_duration(audio.duration/2)
video = concatenate_videoclips([clip1, clip2])
final = video.set_audio(audio)
final.write_videofile(f"output/video_{idx+1}_{harf1}_{harf2}.mp4", fps=24)
print("خلص!")
