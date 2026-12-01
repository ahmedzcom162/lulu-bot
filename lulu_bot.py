import os
import asyncio
import random
import edge_tts
from PIL import Image, ImageDraw, ImageFont

# مجلد الإخراج
os.makedirs("output", exist_ok=True)

# 1. القصة
stories = [
    "كان يا ما كان، في غابة بعيدة، كانت تعيش قطة صغيرة اسمها لولو. كانت لولو تحب المغامرات، وكل يوم تكتشف مكان جديد. وفي يوم، وجدت لولو بابا سحريا، فتحته، ولقت عالم كله ألوان وفرح. ومن يومها، بقت لولو بطلة الغابة كلها.",
    "في يوم من الأيام، قررت لولو القطة الصغيرة أن تذهب في رحلة إلى البحر. جهزت شنطتها، وأخذت معها أكلها المفضل. وعلى الشاطئ، قابلت أصدقاء جدد، ولعبوا مع بعض طول اليوم. وكانت أجمل رحلة في حياتها.",
    "لولو كانت قطة ذكية جدا. في يوم، ضاع صديقها العصفور في الغابة. لولو لم تستسلم، وبدأت تدور عليه في كل مكان، لحد ما لقيته. ومن يومها، بقوا أحسن أصدقاء في العالم كله.",
]

text = random.choice(stories)
print("Story:", text)

# 2. الصوت - صوت بنت بالعربي
async def make_voice():
    communicate = edge_tts.Communicate(text, "ar-EG-SalmaNeural")
    await communicate.save("output/voice.mp3")

asyncio.run(make_voice())
print("Voice done")

# 3. الصورة - خلفية جميلة
W, H = 1080, 1920
img = Image.new("RGB", (W, H), (255, 183, 197))  # لون وردي جميل
draw = ImageDraw.Draw(img)

# عنوان
try:
    font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 80)
    font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 45)
except:
    font_big = ImageFont.load_default()
    font_small = ImageFont.load_default()

draw.text((W//2, 300), "LULU", font=font_big, fill=(255, 255, 255), anchor="mm")
draw.text((W//2, 420), "حكايات لولو", font=font_big, fill=(255, 255, 255), anchor="mm")

# قطة مرسومة بسيطة - دائرة
draw.ellipse([W//2-200, 600, W//2+200, 1000], fill=(255, 255, 255), outline=(255, 100, 150), width=10)
draw.ellipse([W//2-80, 750, W//2-20, 810], fill=(0, 0, 0))
draw.ellipse([W//2+20, 750, W//2+80, 810], fill=(0, 0, 0))
draw.arc([W//2-100, 850, W//2+100, 950], 0, 180, fill=(255, 100, 150), width=8)

draw.text((W//2, 1300), "اسمع حكاية جديدة", font=font_small, fill=(255, 255, 255), anchor="mm")
draw.text((W//2, 1380), "كل يوم مع لولو", font=font_small, fill=(255, 255, 255), anchor="mm")

img.save("output/bg.png")
print("Image done")

# 4. الفيديو
from moviepy import ImageClip, AudioFileClip

audio = AudioFileClip("output/voice.mp3")
video = ImageClip("output/bg.png").with_duration(audio.duration)
video = video.with_audio(audio)
video.write_videofile("output/lulu_video.mp4", fps=24, codec="libx264", audio_codec="aac")
print("Video done!")
