"""Original procedural score and effects. Build with Python, NumPy, SciPy and ffmpeg."""
import math
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
rng=np.random.default_rng(28903)
ROOT=Path(__file__).resolve().parents[1]/'assets'/'sound'
SR=32000
T=math.tau

def time(sec):
    return np.arange(round(sec*SR))/SR
def tone(t,hz):
    return np.sin(T*t*hz)
def chirp(t,f1,f2):
    return np.sin(T*(f1*t+.5*(f2-f1)*t*t/(t[-1]+.00001)))
def env(t,atk,release):
    return np.minimum(1,t/atk)*np.minimum(1,(t[-1]-t)/release)
def pitch(n):
    return 440*2**((n-69)/12)
def noise(t,f=0,kind='low'):
    a=rng.normal(0,1,len(t))
    if f:
        a=signal.sosfilt(signal.butter(2,f,btype=kind,fs=SR,output='sos'),a)
    return a
def save(name,a,target=.72,ogg=False):
    a=np.asarray(a,dtype='float32')
    a=a-np.mean(a)
    a=a*(target/max(.000001,abs(a).max()))
    if ogg:
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','2' if a.ndim==2 else '1',
            '-i','pipe:','-c:a','libvorbis','-q:a','3',str(ROOT/(name+'.ogg'))],input=a.tobytes(),check=True)
    else:
        write(str(ROOT/(name+'.wav')),SR,(a*32760).astype('<i2'))

def hits():
    for name,dur,v in [('click',.082,[76]),('gate',.34,[69,76,81]),('reward',1.57,[62,66,69,76,78,81]),
                    ('coin',.48,[83,90]),('open',.29,[69,73,78]),('alert',.55,[67,64,59]),('error',.28,[49,46]),
                    ('message',.37,[81,76,83])]:
        a=time(dur)*0
        for i,k in enumerate(v):
            start=int(len(a)*i*.67/len(v))
            t=np.arange(len(a)-start)/SR
            x=(tone(t,pitch(k))+.29*tone(t,pitch(k)*2.002)+.13*tone(t,pitch(k)*3.02))*env(t,.004,.03)*np.exp(-t*5.7/dur)
            a[start:]+=x
        save(name,a)
    for name,dur in [('crash',.63),('door',.32),('step',.19),('punch',.24),('spray',.38),('splash',.55),('jump',.37),('land',.29)]:
        t=time(dur)
        if name=='crash':v=.25*noise(t,2300)+noise(t,459)+.2*chirp(t,162,28)+.11*noise(t,5500)*(1+tone(t,155))
        if name=='door':v=(chirp(t,153,41)+noise(t,820))*(1+.62*tone(t,14))+.11*noise(t,3661)
        if name=='step':v=noise(t,734)+noise(t,4761)*.059+.06*tone(t,137)
        if name=='punch':v=chirp(t,137,19)+noise(t,1113)+.19*noise(t,5333)
        if name=='spray':v=.34*signal.chirp(t,878,.19,280,method='logarithmic')+noise(t,3861)
        if name=='splash':v=noise(t,1801)+noise(t,5809)*.39+.024*tone(t,435)
        if name=='jump':v=chirp(t,202,435)*.22+noise(t,1145)*.51
        if name=='land':v=chirp(t,142,38)*.43+noise(t,1389)
        save(name,v*env(t,.023 if name in ('spray','splash','jump') else .0027,.074)*np.exp(-t*5.1/dur))
    t=time(.536)
    save('horn',(tone(t,370)+tone(t,466)+.35*tone(t,737))*env(t,.042,.054))
    t=time(2.)
    a=np.sin(T*(737*t-92*np.cos(T*t)))+.35*np.sin(T*(1474*t-184*np.cos(T*t)))
    save('siren',a)
    t=time(2)
    for key,freq in [('motor',47),('truck',28),('moto',81),('plane',62),('heli',23)]:
        x=t*freq+.028*np.sin(T*3*t)+.014*np.cos(T*6*t)
        a=np.sin(T*x)+.67*np.sin(T*x*2)+.443*np.sin(T*x*3)+.281*np.sin(T*x*4.0)+.129*np.sin(T*x*7)
        if key=='heli':
            a=a*.51+(2.2*noise(t,340)+noise(t,1440))*(.36+.65*np.sin(T*12*t))**2
        else:a+=noise(t,1250)*.39+noise(t,400)
        a*=.84+.105*tone(t,12)+.038*tone(t,28)
        a[:128]*=np.linspace(0,1,128)
        a[-128:]*=np.linspace(1,0,128)
        save(key,a,.86)
    for name in ['skid','wind','rain','surf','city']:
        t=time(6)
        a=noise(t,591)
        if name=='skid':a=noise(t,5110)+.32*np.sin(T*(932*t+.32*tone(t,27)))+.26*tone(t,1527)
        if name=='rain':a=noise(t,3950)+.31*noise(t,9350)
        if name=='wind':a=noise(t,952)*.4+noise(t,237)*1.3
        if name=='surf':a=noise(t,2923)*(.64+.32*tone(t,.5))
        if name=='city':
            a=noise(t,410)+.182*noise(t,2400)
            for s in (.31,.53,1.4,3.8,4.1):
                tt=time(.117)
                st=int(s*SR)
                a[st:st+len(tt)]+=.093*chirp(tt,2471,3120)*env(tt,.023,.067)
        a*=env(t,.19,.19)
        save(name,a,.68,True)

def music(index,bpm,chords,patterns):
    unit=60/bpm
    bars=24
    n=round(SR*unit*4*bars)
    rhythm=np.zeros(n)
    synth=np.zeros(n)
    melody=np.zeros(n)
    def place(track,start,w):
        k=round(start*SR*unit)%n
        end=k+len(w)
        if end>n:
            track[k:]+=w[:n-k]
            track[:end-n]+=w[n-k:]
        else:track[k:end]+=w
    t=time(.59)
    kick=(tone(t,49-4*t)+.41*np.sin(T*(42*t-1.6*np.exp(-t*52))))*np.exp(-t*8.6)
    kick+=.87*chirp(t,177,71)*np.exp(-t*74)
    kick*=env(t,.0013,.058)
    t=time(.32)
    snare=(noise(t,3587)*np.exp(-t*18)+.43*chirp(t,186,79)*np.exp(-t*21))*env(t,.002,.07)
    t=time(.133)
    hat=noise(t,6120,'high')*env(t,.001,.04)*np.exp(-t*42)
    for bar in range(bars):
        start=bar*4
        chord=chords[bar%len(chords)]
        root=chord[0]
        if bar not in (7,15,23):variant=0
        else:variant=1
        for beat in ([0,1,2,3] if index==0 else [0,.75,2,2.5] if index==1 else [0,1.5,2.75]):
            if not (bar==15 and beat>1):place(rhythm,start+beat,kick*.86)
        for beat in ([1,3,3.25,3.75] if variant else [1,3]):place(rhythm,start+beat,snare*.59)
        for k in range(8):
            place(rhythm,start+k*.5+(.033 if index==2 and k%2 else 0),hat*(.075 if k%2==0 else .169))
        for sub in ([0,.75,1.25,2,2.75,3.5] if index==0 else [0,1.5,1.875,2.5,3.25]):
            note=root-12+(12 if sub in (1.25,1.875) else 0)
            t=time(unit*(.71 if index==0 else .82))
            f=pitch(note)
            x=tone(t,f)+.37*tone(t,2*f)+.17*signal.sawtooth(T*t*f,.8)
            place(rhythm,start+sub,x*np.exp(-t*2.7)*env(t,.012,.095)*.586)
        t=time(unit*4.55)
        pad=t*0
        for note in chord:
            f=pitch(note)
            pad+=(tone(t,f)+tone(t,f*1.003)+.31*tone(t,f*2.003)+.11*tone(t,f*3))*.055
        pad*=env(t,.232,.68)*(.67-.17*np.cos(T*t/unit))*(.75+.17*tone(t,.42))
        place(synth,start,pad)
        for k in range(16):
            if k%2==0 and index!=0:continue
            if (bar+k)%7==0 and k>0:continue
            note=chord[[0,2,1,3,1,2,0,2][k%8]]+12
            t=time(unit*.72)
            f=pitch(note)
            arp=tone(t,f)+.264*tone(t,f*2.001)
            place(synth,start+.25*k,.096*arp*env(t,.004,.101)*np.exp(-t*11.7))
        phrase=patterns[bar%len(patterns)]
        for beat,note,dur in phrase:
            if bar in (7,15) and beat>=2:continue
            t=time(unit*dur)
            f=pitch(note+(12 if bar>=16 else 0))
            angle=T*t*f+.113*tone(t,5.)
            if index==0:
                x=np.sin(angle)+.28*np.sin(angle*2.003)+.15*np.sin(angle*3.007)+.173*signal.sawtooth(angle,.52)
            elif index==1:x=np.sin(angle+.76*np.sin(2*angle)*np.exp(-t*4.58))+.33*np.cos(2.001*angle)
            else:x=np.sin(angle*1.003)+.295*np.sin(angle*1.994)+.33*np.sin(angle)
            x*=env(t,.016,.083)*np.exp(-t*1.8)
            place(melody,start+beat,x*.258)
    def channel(k):
        a=rhythm+synth+.29*np.roll(synth,k*273)+melody
        for i in range(1,5):a+=(.45**i)*np.roll(melody,round(SR*unit*(.75*i+k*.122)))
        a=signal.sosfilt(signal.butter(2,10933,fs=SR,output='sos'),a)
        a=np.tanh(a*1.31)
        a[:120]*=np.linspace(0,1,120)
        a[-120:]*=np.linspace(1,0,120)
        return a
    save('radio'+str(index),np.stack([channel(0),channel(1)],axis=1),.87,True)

if __name__=='__main__':
    ROOT.mkdir(exist_ok=True,parents=True)
    hits()
    music(0,116,[(45,52,60,64),(41,48,57,60),(48,55,59,64),(43,50,59,62)],[
        [(0,69,1),(.98,72,.5),(1.54,76,.75),(2.86,74,.92)],[(.24,72,1.38),(2,69,.82),(3,67,.68)],
        [(0,67,.67),(.811,71,.52),(1.5,72,1.61),(3.25,76,.5)],[(0,74,1.731),(2.5,71,.62),(3.25,67,.64)]])
    music(1,98,[(50,53,60,65),(46,53,57,62),(43,50,58,65),(45,52,55,61)],[
        [(.25,65,.48),(.82,69,.54),(1.83,72,.65),(3,69,.68)],[(0,70,.85),(1.25,69,.5),(2,65,1.9)],
        [(.63,62,.63),(1.49,65,.64),(2.65,67,.6),(3.32,65,.56)],[(.5,64,.55),(1.25,61,.64),(2.5,64,1.25)]])
    music(2,84,[(43,50,53,58),(41,48,55,57),(39,46,53,55),(46,53,57,62)],[
        [(.58,70,1.55),(2.5,67,1.2)],[(0,65,1.4),(1.56,64,.86),(2.5,65,1.26)],
        [(0,67,2.1),(2.88,70,.92)],[(0,69,.88),(1.01,65,1.05),(2.5,62,1.48)]])
