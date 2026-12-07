from pathlib import Path
p=Path(__file__).resolve().parent/'preview15.py';s=p.read_text('utf8')
s=s.replace("labels={41:", "labels={3:'陈瑶侧脸与床架',4:'林晓转身时的衣领',27:'林晓抬头时的肩边',35:'林晓转身经过床架',36:'林母开口时的发卷',67:'周明远提问时的下唇阴影',79:'林晓追问时的下颌',113:'林晓低头接电话',114:'林母回应后收口',41:")
p.write_text(s,'utf8')
