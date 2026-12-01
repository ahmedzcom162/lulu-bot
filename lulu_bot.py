import os, requests, datetime, time, random, subprocess
import numpy as np
import wave
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
from moviepy.editor import *

VIDEOS = [
    ("أ", "أسد", "lion", "ب", "بطة", "duck"),
    ("ت", "تفاحة", "apple", "ث", "ثعلب", "fox"),
    ("ج", "جمل", "camel", "ح", "حصان", "horse"),
    ("خ", "خروف", "sheep", "د", "دب", "bear"),
    ("ذ", "ذرة", "corn", "ر", "أرنب", "rabbit"),
    ("ز", "زرافة", "giraffe", "س", "سمكة", "fish"),
    ("ش", "شمس", "sun", "ص", "صقر", "falcon"),
    ("ض", "ضفدع", "frog", "ط", "طاووس", "peacock"),
    ("ظ", "ظرف", "envelope", "ع", "عصفور", "bird"),
    ("غ", "غيمة", "cloud", "ف", "فراشة", "butterfly"),
    ("ق", "قمر", "moon", "ك", "كلب", "dog"),
    ("ل", "ليمون", "lemon", "م", "موز", "banana"),
    ("ن", "نجمة", "star", "هـ", "هلال", "crescent"),
    ("و", "وردة", "rose", "ي", "يد", "hand"),
]

idx = datetime.date.today().toordinal() % len(VIDEOS)
harf1, hayawan1, eng1, harf2, hayawan2, eng2 = VIDEOS[idx]
print(f"فيديو {idx+1} : {harf1} {hayawan1} و {harf2} {hayawan2}")

FONT = "Amiri-Bold.ttf"
if not os.path.exists(FONT):
    try:
        r = requests.get("https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Bold.ttf", timeout=30)
        open(FONT, "wb").write(r.content)
    except Exception as e:
        print(f"Font failed: {e}")

# ============ 1. المزيكا المتغيرة ============
def make_music(path, seed, duration):
    print(f"بنولد مزيكا جديدة - لحن رقم {seed}")
    random.seed(seed)
    sr = 22050
    total = int(sr * duration)
    music = np.zeros(total)
    # سلم موسيقي فرحان - نفس السلم في كل الفيديوهات
    scale = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50, 1174.66]  # دو ري مي صول لا دو ري
    # لحن مختلف في كل فيديو
    melody = [random.choice(scale) for _ in range(int(duration * 2))]
    beat_len = int(sr * 0.5)  # نفس السرعة السريعة
    for i, freq in enumerate(melody):
        start = i * beat_len
        if start >= total: break
        end = min(start + beat_len, total)
        t = np.arange(end - start) / sr
        # بيانو + اكسليفون مع بعض
        note = 0.5 * np.sin(2 * np.pi * freq * t) * np.exp(-t * 3)
        note += 0.3 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 8)
        music[start:end] += note * 0.25
        # سقفة كل 4 ضربات
        if i % 4 == 2:
            clap_len = int(sr * 0.08)
            clap_end = min(start + clap_len, total)
            music[start:clap_end] += np.random.randn(clap_end - start) * 0.12 * np.exp(-np.arange(clap_end - start) / (sr * 0.02))
    music = music / (np.max(np.abs(music)) + 1e-6) * 0.35  # واطي تحت صوت لولو
    music_int = (music * 32767).astype(np.int16)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(music_int.tobytes())
    print("المزيكا خلصت")

# ============ 2. الصور ============
def get_image(name, eng):
    for attempt in range(3):
        try:
            seed = int(time.time()) + attempt * 100
            prompt = f"cute%20cartoon%20little%20girl%20with%20curly%20hair%20pink%20dress%20jumping%20happy%20in%20magical%20forest%20playing%20with%20a%20cute%20{eng}%20kids%20storybook%20style%20bright%20colors"
            url = f"https://image.pollinations.ai/prompt/{prompt}?width=1280&height=720&seed={seed}&model=flux&nologo=true"
            print(f"بنزل {name} - {eng} - محاولة {attempt+1}")
            r = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0"})
            if "image" not in r.headers.get("Content-Type", ""): continue
            open(name, "wb").write(r.content)
            Image.open(name).verify()
            print(f"تمام {name}")
            return
        except Exception as e:
            print(f"فشلت: {e}"); time.sleep(3)
    Image.new("RGB", (1280, 720), (135, 206, 250)).save(name)

def add_harf(image_path, harf, word, out_path, color):
    img = Image.open(image_path).convert("RGB").resize((1280, 720))
    draw = ImageDraw.Draw(img)
    try:
        font_big = ImageFont.truetype(FONT, 260)
        font_word = ImageFont.truetype(FONT, 110)
    except:
        font_big = ImageFont.load_default(); font_word = ImageFont.load_default()
    draw.text((640, 200), harf, fill=color, font=font_big, anchor="mm", stroke_width=8, stroke_fill=(255,255,255))
    draw.text((640, 620), word, fill=(255,255,255), font=font_word, anchor="mm", stroke_width=4, stroke_fill=(0,0,0))
    img.save(out_path)

# ============ 3. الصوت - طبيعي ومليان فرحة ============
def make_voice(text, path):
    # بنجرب صوت طبيعي الأول
    try:
        print("بنجرب صوت edge-tts الطبيعي...")
        cmd = ["edge-tts", "--voice", "ar-EG-SalmaNeural", "--rate=+15%", "--pitch=+15Hz", "--file", path, "--text", text]
        subprocess.run(cmd, timeout=120, check=True)
        print("الصوت الطبيعي تمام")
        return
    except Exception as e:
        print(f"edge-tts فشل {e}، هنرجع لـ gTTS")
    tts = gTTS(text=text, lang='ar', slow=False)
    tts.save(path)

def make_animated_clip(image_path, duration, zoom_in=True):
    base = ImageClip(image_path).set_duration(duration)
    def zoom(t):
        return 1 + 0.12 * (t / duration) if zoom_in else 1.12 - 0.12 * (t / duration)
    # زوم + تنطيط خفيف
    def pos(t):
        jump = abs(np.sin(t * 4)) * 12  # تنطيط
        return ("center", 360 - jump - 360)
    animated = base.resize(zoom).set_position(lambda t: ("center", -abs(np.sin(t*4))*10))
    return animated

os.makedirs("output", exist_ok=True)

# سكريبت مرح - لولو بتدخل، تلاقي الأولى، تودعها، تدخل على التانية
script = f"هييييي! أهلا أهلا يا أصحابي الحلوين! أنا لولو! يلا يلا نلعب في الغابة! بصوا بصوا بصوا! لقيت ايه؟! واووو! حرف {harf1}! {harf1} {hayawan1}! يلا نقول مع بعض بصوت عالي! {harf1}! {harf1} {hayawan1}! برافووو عليكم! باي باي باي يا {harf1}! يلا نكمل نكمل! بصوا تاني! لقيت ايه كمان؟! يييي! حرف {harf2}! {harf2} {hayawan2}! يلا نقول مع بعض! {harf2}! {harf2} {hayawan2}! شطااار أوي! باي باي يا أصحابي الحلوين! أشوفكم بكرة!"

make_voice(script, "voice.mp3")
get_image("scene1.jpg", eng1)
get_image("scene2.jpg", eng2)
add_harf("scene1.jpg", harf1, f"{harf1} {hayawan1}", "final1.jpg", (0, 180, 80))
add_harf("scene2.jpg", harf2, f"{harf2} {hayawan2}", "final2.jpg", (40, 120, 255))

voice = AudioFileClip("voice.mp3")
half = voice.duration / 2
# مزيكا مختلفة لكل فيديو - seed هو رقم الفيديو
make_music("music.wav", seed=1000 + idx, duration=voice.duration)
music = AudioFileClip("music.wav").volumex(0.25)

clip1 = make_animated_clip("final1.jpg", half, zoom_in=True)
clip2 = make_animated_clip("final2.jpg", half, zoom_in=False)
video = concatenate_videoclips([clip1, clip2], method="compose")
# صوت لولو + مزيكا واطية تحته
final_audio = CompositeAudioClip([voice, music.set_duration(voice.duration)])
final = video.set_audio(final_audio)
final.write_videofile(f"output/video_{idx+1}_{harf1}_{harf2}.mp4", fps=24)
print("خلص! 🎉")
