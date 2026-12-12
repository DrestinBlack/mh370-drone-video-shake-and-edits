"""Run python code/audit.py videos/drone.mp4 from the repository root."""
import csv, hashlib, json, subprocess, sys
from fractions import Fraction
from pathlib import Path
import numpy as np
from ae_noise import wiggle

video = Path(sys.argv[1])
assert hashlib.sha256(video.read_bytes()).hexdigest() == 'f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251'
info = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
    '-show_entries','stream=time_base:packet=pts','-of','json',str(video)]))
pts = sorted(int(p['pts']) for p in info['packets'])
assert len(pts)==3282 and set(np.diff(pts))=={Fraction(1,24)/Fraction(info['streams'][0]['time_base'])}
print('Verified SHA-256 and 3281 equal time steps of 1/24 s')

def measure():
    window = np.outer(np.hanning(324), np.hanning(576))
    cmd = ['ffmpeg','-v','error','-i',str(video),'-vf','scale=640:360,format=gray',
           '-fps_mode','passthrough','-f','rawvideo','-']
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for i in range(len(pts)):
            image = np.frombuffer(proc.stdout.read(640*360),np.uint8).reshape(360,640)[18:-18,32:-32]
            spec = np.fft.rfft2((image-image.mean())*window)
            if i:
                cross = old*spec.conj()
                surface = np.fft.irfft2(cross/np.maximum(abs(cross),1e-12))
                peak = np.unravel_index(surface.argmax(),surface.shape)
                shift = []
                for axis,n in enumerate(surface.shape):
                    k = peak[axis]
                    line = surface[:,peak[1]] if axis==0 else surface[peak[0],:]
                    a,b,c = line[[(k-1)%n,k,(k+1)%n]]
                    d = a+c-2*b
                    x = k + ((a-c)/(2*d) if d else 0)
                    shift.append(x-n if x>n/2 else x)
                yield shift
            old = spec
        assert proc.stdout.read()==b'' and proc.wait()==0

steps = np.array(list(measure()))
np.savetxt('steps.csv',steps,delimiter=',',header='vertical,horizontal',comments='',fmt='%.12g')

# At lag k compare observed increments to predicted increments starting at k.
# The mask is fixed across all lags. Missing observations never compress time.
def scan(x, start, axis, fps, phase, limit):
    freq = 12+axis
    count = round(4096*fps/freq)
    t = (np.arange(count+len(x))+start+phase)/fps
    y = np.diff(wiggle(t,freq,10+axis,1+axis))
    keep = np.ones(len(x),bool)
    if limit:
        dev = abs(x-np.median(x))
        keep = dev <= limit*1.4826*np.median(dev)
    z = (x-x[keep].mean())*keep
    denom = np.correlate(y*y,keep,'valid') - np.correlate(y,keep,'valid')**2/keep.sum()
    r = np.correlate(y,z,'valid')/np.sqrt(denom*(z@z))
    assert np.isclose(r[36],np.corrcoef(x[keep],y[36:36+len(x)][keep])[0,1])
    return r, keep.sum()

cases = [(0,1488,24,d,0) for d in [0,-.25,.125,.25,.375,.5]]
cases += [(0,1488,24000/1001,0,0)] + [(0,1488,24,0,k) for k in (3,4,6,8,12)]
cases += [(a,b,24,0,0) for a,b in [(0,239),(240,1488),(240,1319),(1290,1488),(1489,3281),(1640,3281),(0,3281)]]
cases += [(s,s+119,24,d,0) for d in [0,.25] for s in range(0,1320,120)]
with open('audit.csv','w',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow('first last fps phase cutoff axis used r36 rank count best_lag strongest_abs_r_outside_34_38'.split())
    for a,b,rate,delay,cut in cases:
        for j,name in enumerate(['vertical','horizontal']):
            r,n = scan(steps[a:b,j],a,j,rate,delay,cut)
            other = abs(r)[abs(np.arange(len(r))-36)>2]
            writer.writerow([a,b,round(rate,6),delay,cut,name,n,round(r[36],6),
                             1+sum(abs(r)>abs(r[36])),len(r),abs(r).argmax(),round(other.max(),6)])
            if (a,b,rate,delay,cut)==cases[0]:
                np.savetxt(name+'.csv',r,header='r',comments='',fmt='%.9f')
print('Steps below 0.02 px on both axes after frame 1488:',(abs(steps[1488:])<.02).all(1).sum())

# Sensitivity in the contested 120-frame window, using a local median and MAD.
with open('audit.csv','a',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    for d in (0,.25):
        for k in (3,4,6,8,12):
            for j,name in enumerate(['vertical','horizontal']):
                r,n = scan(steps[1200:1319,j],1200,j,24,d,k)
                other = abs(r)[abs(np.arange(len(r))-36)>2]
                writer.writerow([1200,1319,24,d,k,name,n,round(r[36],6),
                                 1+sum(abs(r)>abs(r[36])),len(r),abs(r).argmax(),round(other.max(),6)])

# Signal-level illustration only. Add a known waveform to unrelated simulated motion.
rng = np.random.default_rng(20261212)
for j in range(2):
    noise = rng.standard_normal(1488)
    signal = np.diff(wiggle((np.arange(1489)+36)/24,12+j,10+j,1+j))
    mix = noise + signal/(3*signal.std())
    r,_ = scan(mix,0,j,24,0,0)
    print('Simulation axis',j,'r squared',round(r[36]**2,5),'rank',1+sum(abs(r)>abs(r[36])))

# Plot maxima per bin so a narrow peak is never averaged away.
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 530" width="980" height="530">',
       '<rect width="980" height="530" fill="#101e32"/>',
       '<g font-family="sans-serif" fill="#f2f6fa"><text x="40" y="40" font-size="24">Absolute correlation by starting offset</text>',
       '<text x="40" y="68" font-size="16">Frames 0-1488  /  24 fps  /  zero delay  /  all 1,488 steps</text>']
for i,name in enumerate(['vertical','horizontal']):
    values = abs(np.loadtxt(name+'.csv',skiprows=1))
    base = 256+207*i
    svg.append(f'<text x="75" y="{base-150}" font-size="18">{name.title()}   |   Lag 36   •   {values[36]:.4f}   •   Rank 1 of {len(values):,}</text>')
    for tick in (0,.25,.5):
        y = base-268*tick
        svg.append(f'<path d="M75 {y}h860" stroke="#40526a"/><text x="32" y="{y+5}" font-size="13">{tick}</text>')
    bins = np.array_split(values,430)
    for k,group in enumerate(bins):
        color = '#ffbd58' if group.max()==values[36] else '#52cabe'
        svg.append(f'<path d="M{76+2*k} {base}v{-268*group.max():.2f}" stroke="{color}" stroke-width="2"/>')
    for k in (0,215,429):
        label = sum(map(len,bins[:k])) if k<429 else len(values)-1
        svg.append(f'<text x="{76+2*k}" y="{base+19}" text-anchor="middle" font-size="14">{label}</text>')
svg.append('<text x="40" y="517" font-size="14">Each bar shows the largest |r| in a group of consecutive offsets. Gold marks the group containing lag 36.</text></g></svg>')
Path('lags.svg').write_text('\n'.join(svg))
