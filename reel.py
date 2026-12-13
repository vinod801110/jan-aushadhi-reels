import datetime, pathlib, subprocess, json, asyncio, math
import edge_tts
from PIL import Image, ImageDraw, ImageFont, features
out=pathlib.Path("output"); out.mkdir(exist_ok=True)
day=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date()
topics=[("दवाइयों का खर्च","जेनेरिक दवाओं के बारे में जानें"),("दवा की सही जानकारी","फार्मासिस्ट से सलाह लें"),("दवा की सुरक्षा","एक्सपायरी डेट जरूर देखें"),("दवा का सही उपयोग","डॉक्टर के निर्देश का पालन करें"),("दवा का रखरखाव","लेबल के अनुसार सुरक्षित रखें"),("स्वास्थ्य की देखभाल","दवा खुद से बंद न करें"),("आपके पास जन औषधि","पालीगंज में आपका स्वागत है")]
a,b="पैरासिटामोल 500 मिलीग्राम","बुखार और दर्द में उपयोग तथा जरूरी सावधानियां"
font="/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"
assert features.check("raqm"), "Hindi shaping required"
def run(*args): subprocess.run(args,check=True)
slides=[("पैरासिटामोल 500 मिलीग्राम","क्या आप जानते हैं इसका उपयोग कब होता है?"),("बुखार और दर्द","हल्के से मध्यम दर्द और बुखार में राहत"),("सावधानी जरूरी","अधिक मात्रा से लिवर को गंभीर नुकसान हो सकता है"),("सही सलाह लें","डॉक्टर या फार्मासिस्ट से खुराक पूछें"),("जन औषधि केंद्र","पालीगंज • सुबह 9 से शाम 7 बजे")]
clips=[]
for i,(title,body) in enumerate(slides):
    im=Image.new("RGB",(1080,1920),"#164B8C"); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1080,35),fill="#F58220"); d.rounded_rectangle((65,420,1015,1450),radius=55,fill="white")
    def draw_wrapped(s,y,size,color):
        f=ImageFont.truetype(font,size); lines=[]; line=""
        for w in s.split():
            test=(line+" "+w).strip()
            if d.textlength(test,font=f)>850 and line: lines.append(line); line=w
            else: line=test
        lines.append(line)
        for j,l in enumerate(lines): d.text((540,y+j*(size+25)),l,font=f,fill=color,anchor="mt")
    draw_wrapped(title,620,90,"#164B8C"); draw_wrapped(body,1000,66,"#15803D")
    draw_wrapped("जन औषधि केंद्र • पालीगंज",1650,48,"white")
    p=out/f"slide{i}.png"; im.save(p)
    wav=out/f"voice{i}.mp3"
    asyncio.run(edge_tts.Communicate(title+"। "+body, "hi-IN-SwaraNeural", rate="-5%").save(str(wav)))
    duration=max(5, math.ceil(float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(wav)])))+1)
    clip=out/f"clip{i}.mp4"
    run("ffmpeg","-y","-loop","1","-i",str(p),"-i",str(wav),"-vf","scale=2160:3840,zoompan=z='min(1.04,1+on*0.00015)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=25,format=yuv420p","-af","apad","-t",str(duration),"-r","25","-c:v","libx264","-preset","fast","-c:a","aac",str(clip)); clips.append(clip)
lst=out/"concat.txt"; lst.write_text("".join("file '"+p.name+"'\n" for p in clips))
run("ffmpeg","-y","-f","concat","-safe","0","-i",str(lst),"-c","copy","-movflags","+faststart",str(out/"reel.mp4"))
(out/"caption.txt").write_text(a+"। "+b+"। जन औषधि केंद्र पालीगंज। #JanAushadhi #Paliganj #GenericMedicines",encoding="utf-8")
for p in out.iterdir():
    if p.name not in ("reel.mp4","caption.txt"): p.unlink()
