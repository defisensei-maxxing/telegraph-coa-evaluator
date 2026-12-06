import sys,json
from faster_whisper import WhisperModel
m=WhisperModel("base.en",device="cpu",compute_type="int8")
for f in sys.argv[1:]:
    segs,_=m.transcribe(f,word_timestamps=True,beam_size=5)
    ws=[{"w":w.word.strip(),"s":round(w.start,2),"e":round(w.end,2)} for s in segs for w in s.words]
    json.dump(ws,open(f.rsplit('.',1)[0]+'.words.json','w'))
    print(f,len(ws)); print(' '.join(f"{w['w']}@{w['s']}" for w in ws))
