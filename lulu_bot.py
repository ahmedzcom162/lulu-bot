import os, requests, datetime, time
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
from moviepy.editor import *

VIDEOS = [
    ("أ", "أسد", "ب", "بطة"),
    ("ت", "تفاحة", "ث", "ثعلب"),
    ("ج", "جمل", "ح", "حصان"),
    ("خ", "خروف", "د", "دب"),
    ("ذ", "ذرة", "ر", "أرنب"),
    ("ز", "زرافة", "س", "سمكة"),
    ("ش", "شمس", "ص", "صقر"),
    ("ض", "ضفدع", "ط", "طيارة"),
    ("ظ", "ظرف", "ع", "عصفور"),
    ("غ", "غيمة", "ف", "فراشة"),
    ("ق", "قمر", "ك", "كلب"),
    ("ل", "ليمون", "م", "موز"),
    ("ن", "نجمة", "هـ", "هلال"),
    ("و", "وردة", "ي", "يد"),
]

# فيديو واحد بس كل يوم حسب التاريخ
idx = datetime.date.today().toordinal() % len(VIDEOS)
harf1, hayawan1, harf2, hayawan2 = VIDEOS[idx]
print(f"بعمل فيديو {idx+1} / {len(VIDEOS)} : {harf1} و {harf2}")

if not os.path.exists("Cairo-Bold.ttf"):
    try:
        url = "https://github.com/google/fonts/raw/main/ofl/cairo/Cairo%5Bsln%2Cwght%5D.ttf"
        r = requests.get(url, timeout=30)
        open("Cairo-Bold.ttf", "wb").write(r.content)
    except Exception as e:
        print(f"Font failed: {e}")

def make_fallback(name):
    img = Image.new("RGB", (1280, 720), (34, 139, 34))
    draw = ImageDraw.Draw(img)
    draw.ellipse([400, 200, 880, 600], fill=(255, 220, 100))
    img.save(name)
    print(f"عملت خلفية بديلة لـ {name}")

def get_image(name, prompt):
    animal = prompt.split("finding")[-1].strip()
    for attempt in range(3):
        try:
            seed = int(time.time()) + attempt * 100
            url = f"https://image.pollinations.ai/prompt/cute%20cartoon%20{animal}%20happy%20kids%20pixar%20style%20bright%20colors?width=1280&height=720&seed={seed}&model=flux&nologo=true"
            print(f"بنزل {name} - كرتون - محاولة {attempt+1}")
            r = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0"})
            if "image" not in r.headers.get("Content-Type", ""):
                print("رجع مش صورة، هنجرب تاني")
                continue
            open(name, "wb").write(r.content)
            test = Image.open(name)
            test.verify()
            print(f"تمام {name} كرتون")
            return
        except Exception as e:
            print(f"فشلت محاولة {name}: {e}")
            time.sleep(3)
    make_fallback(name)

def add_harf(image_path, harf, out_path):
    img = Image.open(image_path).convert("RGB")
    img = img.resize((1280, 720))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("Cairo-Bold.ttf", 280)
    except:
        font = ImageFont.load_default()
    draw.text((640, 110), harf, fill=(255, 200, 0), font=font, anchor="mm", stroke_width=10, stroke_fill=(255,255,255))
    img.save(out_path)

os.makedirs("output", exist_ok=True)

script = f"أهلا يا أصحابي الحلوين! أنا لولو! يلا نلعب في الغابة! بصوا بصوا! لقيت ايه؟ حرف {harf1}! {harf1} {hayawan1}! يلا نقول مع بعض .. {harf1} {hayawan1}! باي باي يا {harf1}! يلا نكمل .. بصوا! لقيت حرف {harf2}! {harf2} {hayawan2}! يلا نقول مع بعض .. {harf2} {hayawan2}! باي باي يا {harf2}! باي باي يا أصحابي الحلوين!"
tts = gTTS(text=script, lang='ar', slow=False)
tts.save("voice.mp3")
get_image("scene1.jpg", f"cute girl finding {hayawan1}")
get_image("scene2.jpg", f"cute girl finding {hayawan2}")
add_harf("scene1.jpg", harf1, "final1.jpg")
add_harf("scene2.jpg", harf2, "final2.jpg")
audio = AudioFileClip("voice.mp3")
clip1 = ImageClip("final1.jpg").set_duration(audio.duration/2)
clip2 = ImageClip("final2.jpg").set_duration(audio.duration/2)
video = concatenate_videoclips([clip1, clip2])
final = video.set_audio(audio)
final.write_videofile(f"output/video_{idx+1}_{harf1}_{harf2}.mp4", fps=24)
print("خلص!")
