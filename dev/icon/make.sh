set -e
python scene.py res=1536 spp=112 nx=2400 nv=1900 out=F1.exr yaw=17 dist=2.8 scale=1.32 bend=.22 bph=1.12 pitch=42 sx=-.035 sz=.012 lx=.13
python scene.py res=1536 spp=80 nx=2000 nv=1600 out=F2.exr yaw=17 dist=2.8 scale=1.70 bend=.22 bph=1.12 pitch=42 sx=-.02 sz=.0 lx=.13 lw=.0046
python comp.py F1.png F1.exr "pitch=12,h=1.2,seed=8,amp=.12,wl=1.0,ss_=1"
python comp.py F2.png F2.exr "pitch=12,h=1.2,seed=8,amp=.12,wl=1.0,ss_=1"
python export.py
