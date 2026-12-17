"""Calcul HEOS et rendu des planches p-h. Exécuter depuis ce dossier."""
from pathlib import Path
import numpy as np, CoolProp as C, matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
mpl.rcParams.update({'svg.fonttype':'none','pdf.fonttype':42,'font.family':'DejaVu Sans'})
ink,teal,red,green,blue='#132e44','#006f70','#b3371c','#006747','#145ac4'
fr=lambda x:f'{x:g}'.replace('.',',')
profiles={
'R744':(6,140,60,600,20,1400,100),'R717':(.5,150,-100,2100,100,4500,250),
'R290':(.5,60,0,900,50,2100,100),'R600a':(.2,50,0,900,50,2100,100),'R600':(.2,50,0,900,50,2100,100),'R1270':(.5,60,0,900,50,2100,100),
'R134a':(.5,50,100,560,20,1550,50),'R32':(.5,80,60,720,30,1900,100),
'R22':(.5,60,100,560,20,1550,50),'R404A':(.5,50,100,540,20,1450,50),'R410A':(.5,65,80,600,20,1600,50),'R407C':(.5,60,100,600,20,1550,50),'R507A':(.5,50,100,540,20,1450,50),'R1234yf':(.5,50,100,540,20,1450,50),'R1234ze(E)':(.5,50,100,560,20,1500,50),'R152A':(.5,60,60,720,30,1800,100),'R12':(.5,50,100,500,20,1450,50),'R23':(1,80,60,500,20,1250,50),'R1233zd(E)':(.2,50,100,620,20,1500,50),'R245fa':(.2,50,100,620,20,1500,50),'R170':(1,70,0,900,50,1900,100)}
def draw(code):
    a=C.AbstractState('HEOS',code);a.update(C.QT_INPUTS,0,273.15);dh=a.hmass()/1000-200;ds=a.smass()-1000
    lo,hi,x0,x1,step,s0,ss=profiles[code];pc=a.p_critical()/1e5;tc=a.T_critical()-273.15
    assert a.p_triple()/1e5<lo<pc<hi
    pseudo=code in ['R410A','R404A','R407C','R507A']
    def h():return a.hmass()/1000-dh
    def state():return (h(),a.smass()-ds,1000/a.rhomass(),a.T()-273.15)
    fig=plt.figure(figsize=(420/25.4,297/25.4));ax=fig.add_axes([34/420,34/297,352/420,220/297]);ax.set_yscale('log')
    def txt(x,y,s,n=10,c=ink,ha='left',b=True):fig.text(x/420,y/297,s,color=c,ha=ha,va='center',weight='bold' if b else 'normal',fontsize=n)
    def line(x,y,X,Y,c,w,ls='-'):fig.add_artist(Line2D([x/420,X/420],[y/297,Y/297],color=c,lw=w,ls=ls,transform=fig.transFigure))
    txt(11,282,code,min(23,135/len(code)));line(52,277,52,287,teal,2);txt(56,284,'Diagramme enthalpique',14)
    txt(56,278,('Critique : %.2f °C  ·  %.2f bar abs.'%(tc,pc)).replace('.',',').replace('abs,','abs.'),9,teal)
    for x,s,c,ls in [(136,'Saturation',ink,'-'),(176,'Titre massique x',teal,'-'),(228,'Température (°C)',red,'-'),(280,'Entropie (J/kg/K)',green,'--'),(332,'Volume massique (dm³/kg)',blue,'-.')]:
        line(x,282,x+8,282,c,1.7,ls);txt(x+10,282,s,10,c)
    line(12,273,408,273,ink,1);line(12,16,408,16,ink,.7)
    txt(408,10,f'CoolProp {C.__version__}  /  HEOS {code}'+(' (pseudo-pur)' if pseudo else '')+f'   ·   Référence IIR   ·   {fr(lo)} à {fr(hi)} bar abs.   ·   Mise en forme A. Gibey',9,'#425c71','right',False)
    txt(210,266,'Enthalpie massique  h  (kJ/kg)',10,ink,'center');txt(210,22,'Enthalpie massique  h  (kJ/kg)',11,ink,'center')
    for x in (15,405):txt(x,266,'p (bar)',9,ink,'center')
    txt(34,22,'p : bar absolus  /  échelle logarithmique',9,ink)
    press=[.2,.25,.3,.4,.5,.6,.7,.8,.9,1,1.2,1.4,1.6,1.8,2,2.5,3,3.5,4,4.5,5,6,7,8,9,10,12,14,16,18,20,25,30,35,40,45,50,60,70,80,90,100,120,140,150]
    if code=='R744':press+= [11,13,15,17,19,22,28,55,65,75,85,95,110,130]
    if hi>=140 or hi==65:press.remove(60 if hi==65 else 140)
    press=sorted(set([k for k in press if lo<=k<=hi]+[lo,hi]));ax.set_yticks(press,labels=[fr(k) for k in press]);ax.set_xticks(np.arange(x0,x1+1,step));ax.set_xticks(np.arange(x0,x1,step/10),minor=True)
    ax.set_yticks([v for v in np.round(np.r_[np.arange(.2,1,.05),np.arange(1,5,.1),np.arange(5,10,.2),np.arange(10,20,.5),np.arange(20,50),np.arange(50,150,2)],3) if lo<v<hi and v not in press],minor=True);ax.yaxis.set_minor_formatter(plt.NullFormatter());ax.set(xlim=(x0,x1),ylim=(lo,hi))
    ax.tick_params(which='both',top=True,right=True,labeltop=True,labelright=True,labelsize=9,colors=ink,pad=3);ax.tick_params(which='major',length=5)
    # Axes verticaux à 23 et 397 mm : échelles thermiques côté dessin.
    # Les bandes de lecture sont hors champ de pointage du diagramme.
    for side in ('left','right'):
        ax.spines[side].set_position(('outward',11*72/25.4))
        ax.spines[side].set_color(ink)
    ax.tick_params(axis='y',which='both',direction='out')
    for h_bord in ax.get_xlim():ax.axvline(h_bord,lw=.65,color=ink,zorder=4,clip_on=False)
    ax.set_axisbelow(True);ax.grid(axis='x',lw=.44,color='#a6b5be');ax.grid(axis='y',lw=.53,color='#95a6b1')
    for v in np.arange(x0+step/2,x1,step):ax.axvline(v,color='#c7d2d9',lw=.35,zorder=0)
    sx=352/(x1-x0);sy=220/np.log(hi/lo);used=[]
    def label(x,y,s,c,n=9,ang=0):
        xy=np.array([(x-x0)*sx,sy*np.log(y/lo)])
        if not 5<xy[0]<347 or not 2.5<xy[1]<217.5 or any(np.all(abs(xy-z)<[10,6]) for z in used):return False
        used.append(xy);ax.text(x,y,s,color=c,va='center',ha='center',weight='bold',fontsize=n,rotation=ang,zorder=7,bbox=dict(fc='white',ec='none',pad=.45));return True
    ps=np.unique(np.r_[np.geomspace(lo,pc*.999,310),pc*(1-np.geomspace(.00015 if code=='R404A' else .00001,.1,60))]);sat=[]
    for q in (0,1):
        rr=[]
        for p in ps:a.update(C.PQ_INPUTS,p*1e5,q);rr.append(state())
        sat.append(np.array(rr))
    a.update(C.DmassT_INPUTS,a.rhomass_critical(),a.T_critical());hc=h();ax.scatter(hc,pc,edgecolors='white',color=ink,zorder=9,s=31)
    for q,x,d,nom in [(0,29,1,'Bulle'),(1,391,-1,'Rosée')]:
        H,_,_,T=sat[q].T;assert np.all(np.diff(T)>0)
        ax.plot(np.r_[H,hc],np.r_[ps,pc],color=ink,lw=1.85,zorder=5);txt(x+d*5,266,nom+' (°C)',9,teal,'center');line(x-d*6,34,x-d*6,34+sy*np.log(pc/lo),teal,.65)
        last=-10
        for t in range(int(np.ceil(T[0])),int(np.floor(T[-1]))+1):
            p=np.exp(np.interp(t,T,np.log(ps)));y=34+sy*np.log(p/lo);u=np.interp(t,T,H)
            line(x-d*6,y,x-d*(3.6 if t%5==0 else 4.8),y,teal,.75 if t%5==0 else .38)
            if t%5==0 and y-last>4:txt(x+d*.55,y,str(t).replace('-','−'),8,teal,'center');last=y
            ax.plot([u,u+d*(2.5 if t%10==0 else 1.5 if t%5==0 else .85)/sx],[p,p],color=red,lw=.88 if t%5==0 else .5,zorder=6)
            if t%10==0 and tc-t>2:label(u+d*7/sx,p,str(t).replace('-','−'),red)
    for i in range(1,10):
        X=(1-i/10)*sat[0][:,0]+i/10*sat[1][:,0];ax.plot(np.r_[X,hc],np.r_[ps,pc],color=teal,lw=.68 if i!=5 else 1)
        for ratio in [.035,.58]:
            p=lo*(pc/lo)**ratio;label(np.interp(p,ps,X),p,fr(i/10),teal)
    # Isothermes hors cloche ; échantillonnage resserré près du critique.
    tmax=min(int(a.Tmax()-274),220 if code=='R717' else 170)
    ts=list(range(max(-80,int(np.ceil((a.Tmin()-273.14)/10))*10),tmax+1,20 if code=='R717' else 10))
    if code=='R744':ts=sorted(set(ts+[25,32,35,45]))
    for t in ts:
        if t<tc:
            pb,pr=[np.exp(np.interp(t,r[:,3],np.log(ps))) for r in sat];spans=[(pb,hi),(lo,pr)]
        else:spans=[(lo,hi)]
        for l,r in spans:
            if r<=l*1.0002:continue
            pp=np.unique(np.r_[np.geomspace(l*1.00005,r*.99995,195),np.linspace(max(l*1.00005,pc*.85),min(r*.99995,pc*1.5),200) if r>pc*.85 and l<pc*1.5 else []]);hh=[]
            for pr in pp:
                a.update(C.PT_INPUTS,pr*1e5,t+273.15);hh.append(h())
            assert np.isfinite(hh).all();ax.plot(hh,pp,lw=.79,color=red)
            order=range(len(pp)-1,-1,-1) if l>lo else range(len(pp))
            for k in order:
                if label(hh[k],pp[k],str(t).replace('-','−'),red):break
    # Isentropes et isochores en vapeur puis au-dessus de la pression critique.
    grid=np.r_[np.geomspace(lo,pc*.999,135),np.linspace(pc*1.0001,hi,96)];rows=[]
    for p in grid:
        if p<pc:a.update(C.PQ_INPUTS,p*1e5,1);T=a.T()+(.3 if code in ("R22","R152A") else .002)
        else:T=tc+273.15+(3 if code in ("R22","R152A") else .01)
        row=[]
        for t in np.linspace(T,min(a.Tmax()-.1,570 if code=='R717' else 495),125):
            a.update(C.PT_INPUTS,p*1e5,t);row.append(state()[:3])
        rows.append(row)
    rows=np.array(rows);assert np.all(np.diff(rows,axis=1)>0),np.argwhere(np.diff(rows,axis=1)<=0)[:4]
    vols=[.9,1,1.2,1.5,2,2.5,3,4,5,6,8,10,12,15,20,25,30,40,50,60,80,100,125,150,200,250,300,400,500,600,800,1000,1500,2000,3000]
    for j,c,ls,vals in [(2,blue,'-.',vols),(1,green,'--',range(s0,s0+ss*17,ss))]:
        for val in vals:
            hs=np.array([np.interp(val,r[:,j],r[:,0],left=np.nan,right=np.nan) for r in rows]);ids=np.where((hs>x0)&(hs<x1))[0]
            if len(ids)<4:continue
            ax.plot(hs,grid,color=c,lw=.81,ls=ls)
            for k in sorted(ids[1:-1],key=lambda k:abs(hs[k]-x1+12/sx) if j==2 else abs(k-67)):
                angle=np.degrees(np.arctan2(sy*np.log(grid[k+1]/grid[k-1]),sx*(hs[k+1]-hs[k-1])))
                if np.isfinite(angle) and label(hs[k],grid[k],fr(val),c,8.6,(angle+90)%180-90):break
    name=Path('data')/code
    fig.savefig(str(name)+'.svg')
    if code in ['R744','R717']:fig.savefig(str(name)+'.pdf')
    plt.close(fig);print(code,round(tc,3),round(pc,3),len(used),flush=True)
if __name__=='__main__':
    import sys,traceback
    for code in sys.argv[1:] or profiles:
        draw(code)