import os, requests, datetime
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

if not os.path.exists("Cairo-Bold.ttf"):
    url = "https://github.com/google/fonts/raw/main/ofl/cairo/Cairo%5Bsln%2Cwght%5D.ttf"
    r = requests.get(url)
    open("Cairo-Bold.ttf", "wb").write(r.content)

def get_image(name, prompt):
    url = f"https://image.pollinations.ai/prompt/{prompt}%20cute%20cartoon%20girl%20in%20green%20forest%20happy%20kids%20pixar%20style"
    data = requests.get(url, timeout=60).content
    open(name, "wb").write(data)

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

for i, (harf1, hayawan1, harf2, hayawan2) in enumerate(VIDEOS):
    print(f"بعمل فيديو {i+1} / {len(VIDEOS)} : {harf1} و {harf2}")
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
    final.write_videofile(f"output/video_{i+1}_{harf1}_{harf2}.mp4", fps=24)
    print("خلص!")

print("تم كل الفيديوهات!")
