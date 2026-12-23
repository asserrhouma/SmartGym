from math import atan2, degrees
from statistics import median
from collections import deque

def angle(a,b,c):
    def direction(p):
        return degrees(atan2(p[1]-b[1],p[0]-b[0]))
    delta=abs(direction(a)-direction(c))%360
    return min(delta,360-delta)

def measure(points):
    """Coordonnées en pixels et visibilité. Vue de profil, caméra horizontale."""
    if not points:
        return None
    candidates=[]
    for side in (0,1):
        shoulder,elbow,wrist,hip,knee,ankle=[points[i+side] for i in (11,13,15,23,25,27)]
        dx,dy=abs(shoulder[0]-ankle[0]),ankle[1]-shoulder[1]
        if dy>1.15*dx:
            kind,joint='Squat',(hip,knee,ankle)
        elif dx>1.4*abs(dy):
            kind,joint='Pompe',(shoulder,elbow,wrist)
        else:
            continue
        confidence=min(p[2] for p in (*joint,shoulder,ankle))
        if confidence>=.6 and all((a[0]-b[0])**2+(a[1]-b[1])**2>16 for a,b in zip(joint,joint[1:])):
            candidates.append((confidence,kind,angle(*joint),joint))
    return max(candidates,key=lambda x:x[0])[1:] if candidates else None

class Counter:
    def __init__(self):
        self.totals={k:[0,0] for k in ('Squat','Pompe')}
        self.reset()
    def reset(self):
        self.kind=None
        self.window=deque(maxlen=3)
        self.state='Position haute requise'
        self.low=180
        self.start=None
        self.last=None
    def update(self,t,m):
        if self.last is not None and t-self.last>.35:
            self.reset()
        if not m:
            return 'Corps hors champ ou peu visible'
        kind,value,_=m
        if self.kind!=kind:
            self.reset()
            self.kind=kind
        self.last=t
        self.window.append(value)
        v=median(self.window)
        if v>=155:
            if self.start is not None:
                elapsed=t-self.start
                self.start=None
                complete=self.low<=(100 if kind=='Squat' else 95)
                self.low=180
                if elapsed>=.25:
                    self.totals[kind][int(not complete)]+=1
                    self.state='En haut'
                    return 'Complete' if complete else 'Amplitude courte'
            self.state='En haut'
        elif self.state=='En haut' and v<135:
            self.start=t
            self.state='En mouvement'
        if self.start is not None:
            self.low=min(self.low,v)
        return self.state
