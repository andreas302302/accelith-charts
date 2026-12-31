"""YouTube Short zum What-if-Post 2026-12-23 (Kauf am teuersten Tag jedes Jahres), 9:16.

Rechnet mit charts/szenario/2026-12-23-worst_day_every_year.py; die Zahlen im Bild
werden vor dem Rendern dagegen geprueft (assert).

python charts/szenario/2026-12-23-worst_day_every_year_short.py [stimme.mp3]
Schreibt nach output/: stummes Video, Untertitel (.srt) und mit MP3 das fertige Video.

An eine neue Aufnahme anpassen: FR = Laenge jeder Szene in Bildern (30 je Sekunde),
CAP = Untertitel mit Start und Ende in Sekunden der Tonspur. Die Pausen liefert:
ffmpeg -i stimme.mp3 -af silencedetect=noise=-38dB:d=0.25 -f null -
"""
import os, sys, io, contextlib, textwrap
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")); sys.path.insert(0,R)
VOICE=sys.argv[1] if len(sys.argv)>1 else None; sys.argv=["x"]
ns={"__file__":R+"/charts/szenario/2026-12-23-worst_day_every_year.py","__name__":"calc"}
with contextlib.redirect_stdout(io.StringIO()): exec(open(ns["__file__"]).read(),ns)
import pandas as pd, matplotlib.pyplot as plt, matplotlib.dates as md
from accelith_style import *
plt.rcParams["text.parse_math"]=False
px,days,res,end=ns["px"],ns["days"],ns["res"],ns["end"]
v,p=res["worst"]; f=res["first"][0]; T=pd.Timestamp
idx=px/px.iloc[0]*100; w=days["worst"]
dd=v/v.cummax()-1; low=dd.idxmin(); pk=v.loc[:low].idxmax()
assert round(p.iloc[-1])==165000 and f"{end['worst']/1e6:.2f}"=="1.16" and f"{end['first']/1e6:.2f}"=="1.36"
assert round(dd.min()*100)==-53 and f"{pk:%Y-%m}"=="2007-10" and f"{low:%Y-%m}"=="2009-03"
assert "2000-03" in [f"{d:%Y-%m}" for d in w] and "2007-10" in [f"{d:%Y-%m}" for d in w]
NOTE=("Historical data for one period, 1994 to December 18, 2026. Before taxes and costs. "
      "No forecast. Not investment advice. Source: Yahoo Finance, SPY adjusted close.")
def base(title,sub,xlim,ylim,yt,yl,step,axbox=(.15,.33,.62,.36)):
    fig=plt.figure(figsize=(10.8,19.2),dpi=100,facecolor=NAVY)
    fig.text(.08,.915,"A C C E L I T H",fontsize=19,color=MUTED,family=SERIF)
    fig.text(.08,.89,title,fontsize=47,color=WHITE,family=SERIF,va="top",linespacing=1.12)
    if sub: fig.text(.08,.765,sub,fontsize=23,color=MUTED,va="top",linespacing=1.25)
    fig.text(.08,.265,"\n".join(textwrap.wrap(NOTE,64)),fontsize=17,color=MUTED,va="top",linespacing=1.3)
    ax=fig.add_axes(axbox,facecolor=NAVY)
    for s in ("top","right","left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(STEEL); ax.tick_params(colors=MUTED,labelsize=21,length=0,pad=8); ax.tick_params(axis="x",pad=20)
    ax.grid(axis="y",color=STEEL,alpha=.25); ax.set_xlim(T(xlim[0]),T(xlim[1])); ax.set_ylim(*ylim)
    ax.set_yticks(yt,yl); ax.xaxis.set_major_locator(md.YearLocator(step)); ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
    return fig,ax
def lab(ax,x,y,t,c,dx=16,dy=0,ha="left",va="center",fs=25):
    ax.annotate(t,(x,y),xytext=(dx,dy),textcoords="offset points",color=c,fontsize=fs,ha=ha,va=va,annotation_clip=False,linespacing=1.2)
def dot(ax,x,y,c,s=130): ax.scatter([x],[y],color=c,s=s,zorder=5,clip_on=False)
IS="S&P 500 fund with dividends reinvested,\nstart of 1994 = 100"
AS="Account value, $5,000 a year\non the most expensive day"
import os,subprocess,sys
import numpy as np
from multiprocessing import Pool
OUT=os.path.join(R,"output"); FPS=30; FR=[342,292,298,398,375,344]; DUR=[x/30 for x in FR]; XF=.4
ez=lambda t,a,b:float(.5-.5*np.cos(np.pi*np.clip((t-a)/(b-a),0,1)))
fade=lambda t,a,d=.4:float(np.clip((t-a)/d,0,1))
D=lambda s:md.date2num(T(s))
K=lambda n:[f"${i}K" if i else "$0" for i in n]
L=px.index[-1]; NX=md.date2num(px.index); VX=md.date2num(v.index); FX=md.date2num(f.index); PX=md.date2num(p.index)
def cut(X,Y,x):
    k=max(1,int(np.searchsorted(X,x,"right"))); return X[:k],np.asarray(Y)[:k]
def an(ax,x,y,t,c,dx=16,dy=0,ha="left",va="center",fs=25):
    lab(ax,x,y,t,c,dx,dy,ha,va,fs); return ax.texts[-1]
class S1:
    def __init__(s):
        s.fig,s.ax=base("$5,000 a year,\nalways at the high",IS,("1994-01-01","2000-01-01"),(0,500),range(0,501,100),[str(i) for i in range(0,501,100)],1)
        s.l,=s.ax.plot([],[],color=MUTED,lw=3); s.d=[(md.date2num(x),idx[x]) for x in w if x.year<2008]
        s.sc=s.ax.scatter([],[],color=GOLD,s=130,zorder=5,clip_on=False)
        q=s.d[3]; s.t=an(s.ax,*q,"$5,000 invested\nat each year's high",GOLD,-18,34,"right")
    def pts(s,x,big=()):
        P=[q for q in s.d if q[0]<=x]; s.sc.set_offsets(P or np.empty((0,2))); s.sc.set_sizes([300 if i in big else 130 for i in range(len(P))])
    def up(s,t):
        x=D("1994-12-30")+(D("1999-12-31")-D("1994-12-30"))*ez(t,.3,7.6)
        s.l.set_data(*cut(NX,idx,x)); s.pts(x); s.t.set_alpha(fade(t,7.5))
class S2(S1):
    def __init__(s):
        super().__init__(); s.fig.texts[1].set_text("Buying right\nat the peaks"); s.t.set_visible(False)
        s.a=an(s.ax,*s.d[6],"March 2000",WHITE,0,34,"center",fs=29); s.b=an(s.ax,*s.d[13],"October 2007",WHITE,-10,38,"center",fs=29)
    def up(s,t):
        z=ez(t,.2,5.2); x0=D("1999-12-31"); x=x0+(D("2007-12-31")-x0)*z
        s.ax.set_xlim(D("1994-01-01"),D("2000-01-01")+(D("2008-01-01")-D("2000-01-01"))*z); s.ax.set_ylim(0,500)
        s.ax.xaxis.set_major_locator(md.YearLocator(1 if z<.35 else 4))
        s.l.set_data(*cut(NX,idx,x)); s.pts(x,(6,13)); s.a.set_alpha(float(x>s.d[6][0])*fade(t,.9)); s.b.set_alpha(fade(t,4.9))
class S3:
    def __init__(s):
        s.fig,s.ax=base("Down 53% from\nOct 2007 to March 2009",AS,("1994-01-01","2009-12-31"),(0,150e3),[0,5e4,1e5,1.5e5],K([0,50,100,150]),4)
        s.p,=s.ax.plot([],[],color=WHITE,lw=2.5,ls=(0,(4,3))); s.l,=s.ax.plot([],[],color=GOLD,lw=3.5)
        s.h,=s.ax.plot([],[],color=GOLD,lw=6); s.dt=s.ax.scatter([],[],color=GOLD,s=170,zorder=5,clip_on=False)
        s.pd=s.ax.scatter([],[],color=WHITE,s=90,zorder=4,clip_on=False)
        s.k=an(s.ax,pk,v[pk],"$121K",GOLD,0,30,"center"); s.a=an(s.ax,low,v[low],"$56K\nvalue",GOLD,22,-8); s.b=an(s.ax,low,p[low],"$75K\npaid in",WHITE,22,12)
    def up(s,t):
        a,b,c=VX[0],md.date2num(pk),md.date2num(low); x=a+(b-a)*ez(t,.2,2.0) if t<2.0 else b+(c-b)*ez(t,2.2,4.5)
        X,Y=cut(VX,v,x); s.l.set_data(X,Y); s.dt.set_offsets([[X[-1],Y[-1]]]); m=X>=b; s.h.set_data(X[m],Y[m])
        P=cut(PX,p,x); s.p.set_data(*P); s.pd.set_offsets([[P[0][-1],P[1][-1]]])
        s.k.set_alpha(fade(t,1.9)); s.a.set_alpha(fade(t,4.5)); s.b.set_alpha(fade(t,5.2))
class S4:
    def __init__(s):
        s.fig,s.ax=base("$165,000 paid in,\n$1.16 million at the end",AS,("1994-01-01","2009-12-31"),(0,150e3),[0],["$0"],4)
        s.p,=s.ax.plot([],[],color=WHITE,lw=2.5,ls=(0,(4,3))); s.l,=s.ax.plot([],[],color=GOLD,lw=3.5)
        s.dt=s.ax.scatter([],[],color=GOLD,s=130,zorder=5,clip_on=False); s.pd=s.ax.scatter([],[],color=WHITE,s=90,zorder=4,clip_on=False)
        s.a=an(s.ax,L,v.iloc[-1],"$1.16M\nvalue",GOLD); s.b=an(s.ax,L,p.iloc[-1],"$165K\npaid in",WHITE)
    def up(s,t):
        z=ez(t,.5,7.6); c=md.date2num(low); x=c+(VX[-1]-c)*z
        s.ax.set_xlim(D("1994-01-01"),D("2009-12-31")+(VX[-1]-D("2009-12-31"))*z)
        X,Y=cut(VX,v,x); top=150e3*10**ez(t,.6,6.2); top=max(top,Y.max()*1.08) if t<6.2 else 1.5e6; s.ax.set_ylim(0,min(top,1.5e6)); top=min(top,1.5e6)
        n=[0,50,100,150] if top<3e5 else [0,200,400,600] if top<8e5 else None
        s.ax.set_yticks([i*1e3 for i in n],K(n)) if n else s.ax.set_yticks(Y_[0],Y_[1])
        s.ax.xaxis.set_major_locator(md.YearLocator(4 if z<.6 else 8))
        s.l.set_data(X,Y); s.dt.set_offsets([[X[-1],Y[-1]]]); P=cut(PX,p,x); s.p.set_data(*P); s.pd.set_offsets([[P[0][-1],P[1][-1]]])
        s.a.set_alpha(fade(t,7.7)); s.b.set_alpha(fade(t,7.4))
Y_=([0,5e5,1e6,1.5e6],["$0","$500K","$1M","$1.5M"])
class S5:
    def __init__(s):
        s.fig,s.ax=base("Timing had a price,\nstaying in mattered more","Account value, $5,000 a year, first trading\nday against most expensive day",("1994-01-01","2026-12-18"),(0,1.5e6),*Y_,8)
        s.m,=s.ax.plot([],[],color=MUTED,lw=3); s.ax.plot(VX,v,color=GOLD,lw=3.5); dot(s.ax,L,v.iloc[-1],GOLD)
        s.dt=s.ax.scatter([],[],color=MUTED,s=130,zorder=4,clip_on=False)
        s.a=an(s.ax,L,f.iloc[-1],"$1.36M\nfirst\ntrading day",MUTED,dy=22,fs=23); an(s.ax,L,v.iloc[-1],"$1.16M\nworst day",GOLD,dy=-26,fs=23)
    def up(s,t):
        x=FX[0]+(FX[-1]-FX[0])*ez(t,.4,4.8); X,Y=cut(FX,f,x); s.m.set_data(X,Y); s.dt.set_offsets([[X[-1],Y[-1]]]); s.a.set_alpha(fade(t,4.8))
class S6:
    def __init__(s):
        s.fig,ax=base("","",("1994-01-01","2026-12-18"),(0,1),[],[],8); ax.remove(); F=s.fig.text
        s.q=F(.08,.83,"Do you invest on\na fixed date, or wait\nfor a better price?",fontsize=56,color=WHITE,family=SERIF,va="top",linespacing=1.15)
        s.h=F(.08,.83,"You only know the high\nin hindsight, a fixed date\nyou know in advance",fontsize=50,color=WHITE,family=SERIF,va="top",linespacing=1.15)
        s.r=[F(.08,.565,"$1.36M",fontsize=66,color=MUTED),F(.08,.54,"first trading day of each year",fontsize=26,color=MUTED),
             F(.08,.46,"$1.16M",fontsize=66,color=GOLD),F(.08,.435,"most expensive day of each year",fontsize=26,color=GOLD),
             F(.08,.385,"$5,000 a year from 1994 on, $165,000 paid in",fontsize=23,color=MUTED)]
    def up(s,t):
        s.h.set_alpha(1-fade(t,5.85,.3)); s.q.set_alpha(fade(t,6.15,.3))
        for i,r in enumerate(s.r): r.set_alpha(fade(t,[.8,.8,1.4,1.4,2][i]))
# Untertitel: (Start, Ende) in Sekunden der Tonspur
CAP=[(0, 4.46, 'Imagine you put $5,000\ninto an S&P 500 fund'),
     (4.46, 7.35, 'every year from 1994 on,'),
     (7.35, 10.95, 'and you always picked the\nmost expensive day of the year.'),
     (11.35, 15.75, 'In March 2000, you bought at the\ntop of the dot-com bubble.'),
     (15.75, 20.75, 'In October 2007, you bought at the\npeak before the financial crisis.'),
     (21.15, 25.95, 'By March 2009, your account had\nlost more than half its value'),
     (25.95, 28.75, 'and was worth well below\nwhat you had paid in.'),
     (28.75, 30.6, 'You still never sold.'),
     (31.1, 36.6, 'By December 2026,\nthe $165,000 you paid in'),
     (36.6, 40.15, 'had grown to about $1.16 million,'),
     (40.15, 43.95, 'with dividends reinvested,\nbefore taxes and costs.'),
     (44.35, 47.55, 'Buying on the first trading day\nof each year instead'),
     (47.55, 50.85, 'would have led to\nabout $1.36 million.'),
     (50.85, 53.55, 'So bad timing had a real price,'),
     (53.55, 56.4, 'but staying invested\nmattered far more.'),
     (56.8, 59.7, "You only know the year's high\nin hindsight,"),
     (59.7, 62.8, 'but you can set a fixed date\nin advance.'),
     (62.8, 64.8, 'Do you invest on a fixed date,'),
     (64.8, 67.3, 'or do you wait for a better price?')]
def cap(g): return next((x for a,b,x in CAP if a<=g-.3<b),"")
C=[S1,S2,S3,S4,S5,S6]
def grab(o,t,g=None):
    if not hasattr(o,'c'): o.c=o.fig.text(.08,.318,"",fontsize=31,color=WHITE,va="center",linespacing=1.2)
    x=""; o.c.set_text(x)
    o.c.set_bbox(dict(boxstyle="square,pad=0.35",fc="#1C3560",ec="none") if x else None)
    o.up(t); o.fig.canvas.draw(); return np.asarray(o.fig.canvas.buffer_rgba())[:,:,:3].copy()
def job(a):
    i,f0,f1=a; o=C[i](); prev=None
    if i and f0<XF*FPS: q=C[i-1](); prev=grab(q,DUR[i-1]).astype(float)
    fn=f"{OUT}/tmp/{i}_{f0:04d}.mp4"
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","17","-preset","veryfast","-pix_fmt","yuv420p",fn],stdin=subprocess.PIPE)
    for k in range(f0,f1):
        im=grab(o,k/FPS,(sum(FR[:i])+k)/FPS); g=k/(XF*FPS)
        if prev is not None and g<1: im=(prev*(1-g)+im*g).astype("uint8")
        pr.stdin.write(im.tobytes())
    pr.stdin.close(); assert pr.wait()==0; return fn
if __name__=="__main__":
    os.makedirs(f"{OUT}/tmp",exist_ok=True)
    J=[(i,a,min(a+60,d)) for i,d in enumerate(FR) for a in range(0,d,60)]
    with Pool(os.cpu_count()) as P: fs=P.map(job,J,chunksize=1)
    open(f"{OUT}/tmp/l.txt","w").write("".join(f"file '{x}'\n" for x in fs))
    silent=f"{OUT}/worst_day_short_silent.mp4"; final=f"{OUT}/worst_day_short.mp4"
    subprocess.check_call(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{OUT}/tmp/l.txt","-c","copy","-movflags","+faststart",silent])
    ts=lambda t:"%02d:%02d:%02d,%03d"%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000)
    open(f"{OUT}/worst_day_short_en.srt","w").write("\n".join(f"{n}\n{ts(a+.3)} --> {ts(min(b+.3,sum(FR)/FPS-.1))}\n{x}\n" for n,(a,b,x) in enumerate(CAP,1)))
    if VOICE:
        subprocess.check_call(["ffmpeg","-y","-loglevel","error","-i",silent,"-i",VOICE,"-filter_complex","[1:a]loudnorm=I=-15:TP=-1.5:LRA=7,adelay=300:all=1,apad[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-t",str(sum(FR)/FPS),"-movflags","+faststart",final])
