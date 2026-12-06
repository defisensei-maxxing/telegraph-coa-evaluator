import sys,subprocess,numpy as np
SR=16000
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.int16).astype(float)
h=int(SR*.01); n=len(x)//h; db=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1)-90
q=db<float(sys.argv[2]) if len(sys.argv)>2 else db<-48
mn=float(sys.argv[3]) if len(sys.argv)>3 else .25
i=0;out=[]
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]: j+=1
        if (j-i)/100>=mn: out.append((i/100,j/100))
        i=j
    else: i+=1
print(' '.join(f"{a:.2f}-{b:.2f}" for a,b in out))
