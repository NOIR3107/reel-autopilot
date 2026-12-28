"""The run, in seconds of the whole reel (120 beats a minute). P = (moment it reaches you, move, thing, called out, changes side). Used by shots.py, hud.py and mix.py."""
P=[(2.5,'R','hand',1,0),(4.,'L','house',1,0),(5.5,'D','horn',1,0),(7.,'R','house',1,0),
 (8.5,'L','hand',1,0),(9.5,'D','horn',1,0),(10.5,'R','house',1,0),(11.5,'L','house',1,0),(12.5,'R','hand',1,0),(13.5,'D','hand',1,0),
 (16.,'L','hand',0,1),(17.5,'R','hand',0,1),(19.,'D','horn',0,0),(20.5,'R','hand',0,1),
 (21.5,'L','house',0,0),(22.,'R','house',0,0),(22.5,'D','horn',0,0),(23.,'L','hand',0,0),(23.5,'R','house',0,0),(24.,'L','house',0,0),(24.5,'D','horn',0,0),(25.,'R','hand',0,0)]
SP=[(0,7.),(1.2,8.),(7.2,8.),(7.7,11.5),(13.6,11.5),(21.,11.5),(21.4,16.),(25.1,16.),(26.5,1.6),(27.9,1.6),(28.1,6.),(30.95,0.)] # speed over time, metres a second
LV=[(0.,'MOVE YOUR','REAL HEAD','#ffc233'),(7.2,'LEVEL 2','FASTER!','#ff8a2a'),(13.7,'LEVEL 3','HE IS ANGRY!','#ff4a3a'),(20.8,'LAST LEVEL','GOOD LUCK!','#ff2a55'),(25.4,'','YOU MADE IT!','#ffe27a'),(27.,'','',''),(28.35,'HOW MANY DID','YOU DODGE?','#ffc233')]
def dist(t): # metres run at time t
    d=0.
    for (a,u),(b,v) in zip(SP,SP[1:]):
        if t<=a: break
        q=min(t,b)-a; d+=u*q+(v-u)/(b-a)*q*q/2
    return d
assert all(b[0]>a[0] for a,b in zip(P,P[1:])) and len(P)==22
