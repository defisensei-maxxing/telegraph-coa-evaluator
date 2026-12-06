import sys,re,json,subprocess
def pauses(f):
    o=subprocess.run(['python3','/home/claude/films/lib/pauses.py',f,'-45','0.3'],capture_output=True,text=True).stdout.split()
    return [tuple(map(float,x.split('-'))) for x in o]
def align(f,script):
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    P=pauses(f)
    start=P[0][1] if P and P[0][0]<0.05 else 0.0
    end=P[-1][0] if P and P[-1][1]>dur-0.05 else dur
    sents=[s.strip() for s in re.split(r'(?<=[.?!])\s+',re.sub(r'\[[^\]]+\]','',script)) if s.strip()]
    W=[len(s.split()) for s in sents]; tot=sum(W); cum=0; out=[]; prev=start
    mids=[(a+b)/2 for a,b in P]
    for i,(s,w) in enumerate(zip(sents,W)):
        cum+=w; t=start+(end-start)*cum/tot
        if i<len(sents)-1:
            near=[m for m in mids if abs(m-t)<2.2 and m>prev+0.5]
            if near: t=min(near,key=lambda m:abs(m-t))
        else: t=end
        out.append([round(prev,2),round(t,2),s]); prev=t
    return out
if __name__=='__main__':
    print(json.dumps(align(sys.argv[1],open(sys.argv[2]).read()),indent=0))
