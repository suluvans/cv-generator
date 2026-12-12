import numpy as np, wave
SR=44100; D=15.0; N=int(SR*D); out=np.zeros(N)
def add(sig,t):
    i=int(t*SR); j=min(N,i+len(sig)); out[i:j]+=sig[:j-i]
def tt(d): return np.arange(int(d*SR))/SR
def f(n): return 440*2**((n-69)/12)
def bell(n,d=.45,a=.18):
    x=tt(d); e=np.exp(-x*7)*np.minimum(1,x*200)
    return a*e*(np.sin(2*np.pi*f(n)*x)+.35*np.sin(2*np.pi*2*f(n)*x)+.1*np.sin(2*np.pi*3*f(n)*x))
def bass(n,d=.45,a=.22):
    x=tt(d); e=np.exp(-x*4)*np.minimum(1,x*100)
    return a*e*(2/np.pi)*np.arcsin(np.sin(2*np.pi*f(n)*x))
def boing(a=.3):
    x=tt(.45); fr=180+260*np.exp(-x*6)+40*np.sin(2*np.pi*14*x); ph=2*np.pi*np.cumsum(fr)/SR
    return a*np.sin(ph)*np.exp(-x*5)*np.minimum(1,x*300)
def chirp(a=.18):
    x=tt(.12); fr=2200+1800*x/.12; ph=2*np.pi*np.cumsum(fr)/SR; return a*np.sin(ph)*np.sin(np.pi*x/.12)
def sparkle(n,a=.07):
    x=tt(.3); return a*np.sin(2*np.pi*f(n)*x)*np.exp(-x*14)
def hat(a=.03):
    x=tt(.05); return a*np.random.randn(len(x))*np.exp(-x*90)
def whoosh(d=2.4,a=.12):
    x=tt(d); nz=np.random.randn(len(x)); nz=np.convolve(nz,np.ones(30)/30,'same'); return a*nz*np.sin(np.pi*x/d)**2
np.random.seed(3)
B=.5; start=.5
chords=[(48,[60,64,67]),(43,[59,62,67]),(45,[60,64,69]),(41,[60,65,69])]
mel=[[72,74,76,79, 76,74,72,74],[74,76,79,81, 79,76,74,71],[72,76,81,79, 76,74,72,76],[77,76,74,72, 74,76,79,0]]
bar=0; t0=start
while t0<14.6:
    root,ch=chords[bar%4]; m=mel[bar%4]
    for b in range(4):
        tb=t0+b*B
        if tb>14.6: break
        add(bass(root if b%2==0 else root+7),tb)
        if b%2==1: add(bell(ch[1]-12,.3,.05)+bell(ch[2]-12,.3,.05),tb)
        add(hat(),tb+B/2); add(hat(.015),tb)
    for k,n in enumerate(m):
        tk=t0+k*B/2
        if n and tk<14.6 and t0>=start+2*B*4*0.5: add(bell(n,.4,.12),tk)
    bar+=1; t0+=4*B
add(whoosh(),0.1)
for h in [2.4,3.05,3.7,8.2,9.1,10.8,11.6,12.4]: add(boing(),h)
for c in [5.4,5.6,7.0,7.15,7.35,7.5]: add(chirp(),c)
for k,n in enumerate([72,76,79,84,88]): add(bell(n,.5,.12),1.6+k*.07)
for k in range(7): add(bell(84+(k%3)*3,.25,.06),7.3+k*.22)
for k in range(30): add(sparkle(int(84+np.random.randint(0,12))),10.3+np.random.rand()*2.4)
for k,n in enumerate([72,76,79,84]): add(bell(n,1.5,.14),12.9+k*.09)
env=np.ones(N); x=np.arange(N)/SR; env*=np.clip((15-x)/0.6,0,1)
out*=env; out/=max(1e-9,np.abs(out).max()/0.85)
d=(out*32767).astype(np.int16); w=wave.open('audio.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close()
print('ok')
