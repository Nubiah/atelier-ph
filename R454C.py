"""R454C | A3 paysage. Python, CoolProp 8.1.0, matplotlib, numpy.
Réseau haute pression et enveloppe de phase. Source : CoolProp HEOS R454C.mix.
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams['svg.fonttype']='none'
import CoolProp as CP

TITRES = np.arange(1,10)/10
TEMPERATURES = range(-50,131,10)
ENTROPIES = range(1700,2151,50)
VOLUMES = [10,12,15,20,25,30,40,50,60,80,100,125,150,200,250,300,400,500,600] # dm³/kg
blue = '#145ac4'
SVG = False
# Calage IIR du mélange ; Q d'entrée molaire, Qmass de sortie massique.
FLUIDE='R454C.mix'
a = CP.AbstractState('HEOS',FLUIDE)
a.update(CP.QT_INPUTS,0,273.15)
dh,ds = a.hmass()/1000-200, a.smass()-1000
print('Décalages à soustraire (kJ/kg et J/kg/K) :',dh,ds)
p = np.unique(np.r_[np.geomspace(.5,24,85),5.])
sat=[]; gaz=[]
for bar in p:
    ligne=[]
    for q in np.linspace(0,1,21):
        a.update(CP.PQ_INPUTS,bar*1e5,q)
        ligne.append([a.Qmass(),a.hmass()/1000-dh,a.T()-273.15])
    sat.append(ligne)
    if bar==5: print('5 bar abs. : bulle, rosée (°C)',ligne[0][2],ligne[-1][2])
    # Grille vapeur seulement, à partir de la rosée.
    def etat(): return [a.hmass()/1000-dh,a.T()-273.15,a.smass()-ds,1000/a.rhomass()]
    vapeur=[etat()]
    a.specify_phase(CP.iphase_gas)
    for t in np.linspace(a.T(),460,150)[1:]:
        a.update(CP.PT_INPUTS,bar*1e5,t)
        vapeur.append(etat())
    a.unspecify_phase()
    gaz.append(vapeur)
sat=np.array(sat); gaz=np.array(gaz)
assert np.all(np.diff(sat[:,:,0],axis=1)>0) and np.all(np.diff(gaz,axis=1)>0)

# Nouvelle instance : ne pas modifier la résolution des états PQ précédents.
env=CP.AbstractState('HEOS',FLUIDE)
crit,=[c for c in env.all_critical_points() if c.stable and c.p>0]
env.specify_phase(CP.iphase_gas)
env.update(CP.DmolarT_INPUTS,crit.rhomolar,crit.T)
hc=env.hmass()/1000-dh; pc=crit.p/1e5
env.unspecify_phase()
env.build_phase_envelope('very fine')
e=env.get_phase_envelope_data()
# Sur les deux branches de l'enveloppe, la colonne vap suit la composition globale.
pe=np.asarray(e.p)/1e5; he=np.asarray(e.hmolar_vap)/env.molar_mass()/1000-dh
te=np.asarray(e.T)-273.15; qe=np.asarray(e.Q)
branches={}
for j in [0,-1]:
    ids=np.where((qe==-j)&(pe>20))[0]
    ids=ids[np.argsort(pe[ids])]
    ids=ids[np.r_[True,np.diff(pe[ids])>1e-8]]
    assert np.all(np.diff(pe[ids])>0)
    err=abs(np.interp(24,pe[ids],he[ids])-sat[-1,j,1]);print('Écart au raccord (kJ/kg)',err)
    assert err<.6
    ids=ids[pe[ids]>24]
    branches[j]=(np.r_[p,pe[ids]],np.r_[sat[:,j,1],he[ids]],np.r_[sat[:,j,2],te[ids]])
print("Enveloppe brute",branches[0][1][-1],hc,branches[-1][1][-1])
print('Critique °C, bar, kJ/kg :',crit.T-273.15,pc,hc,'pic échantillonné',max(pe))

# Continuation à titre massique fixé. Le contraste de densité sert de
# paramètre : il tend vers zéro au critique même si p cesse de croître.
L,V=[CP.AbstractState('HEOS',FLUIDE) for _ in range(2)]
L.specify_phase(CP.iphase_liquid);V.specify_phase(CP.iphase_gas)
z=np.array(a.get_mass_fractions())
def suite(x):
    a.update(CP.PQmass_INPUTS,24e5,x)
    L.set_mole_fractions(a.mole_fractions_liquid()); V.set_mole_fractions(a.mole_fractions_vapor())
    delta=a.saturated_liquid_keyed_output(CP.iDmass)-a.saturated_vapor_keyed_output(CP.iDmass)
    u=np.r_[np.array(V.get_mass_fractions())[:-1]-np.array(L.get_mass_fractions())[:-1], a.saturated_vapor_keyed_output(CP.iDmass)/500,a.T()/350]
    sol=[]; prev=None
    for d in np.linspace(delta,22,55):
        def resid(w):
            dif=np.r_[w[:-2],-sum(w[:-2])]
            L.set_mass_fractions(z-x*dif);V.set_mass_fractions(z+(1-x)*dif)
            L.update(CP.DmassT_INPUTS,w[-2]*500+d,w[-1]*350)
            V.update(CP.DmassT_INPUTS,w[-2]*500,w[-1]*350)
            return np.r_[np.log(np.array(L.fugacities())/np.array(V.fugacities())),(L.p()-V.p())/4e6]
        w=u.copy() if prev is None else 2*u-prev
        for it in range(15):
            f=resid(w)
            if max(abs(f))<2e-10:break
            J=np.column_stack([(resid(w+b)-f)/1e-7 for b in np.eye(len(w))*1e-7])
            w-=np.linalg.solve(J,f)
        else:raise RuntimeError((x,d,f))
        prev,u=u,w
        sol.append([(L.hmass()*(1-x)+V.hmass()*x)/1000-dh,L.p()/1e5,L.T()-273.15])
    assert abs(sol[0][1]-24)<.001 and abs(sol[-1][1]-pc)<.05
    return np.array(sol)

# Comparer les deux limites au calcul indépendant de l'enveloppe HEOS.
for j in [0,-1]:
    hs,ps,ts=suite(-j).T
    bp,bh,bt=branches[j]
    mask=(bp>24)&(bh>=min(hs))&(bh<=max(hs))
    dif=max(abs(np.interp(bh[mask],np.sort(hs),ps[np.argsort(hs)])-bp[mask]))
    print('Contrôle enveloppe, écart en bar',dif);assert dif<.08
    branches[j]=(np.r_[p,ps[1:]],np.r_[sat[:,j,1],hs[1:]],np.r_[sat[:,j,2],ts[1:]])

assert branches[0][1][-1]<hc<branches[-1][1][-1]
def limite(t,q):
    bp,bh,bt=branches[-q]; end=bt.argmax()+1
    if t<bt[0]: return .5
    if t>bt[end-1]:return 50.
    if t<=50:
        a.update(CP.QT_INPUTS,q,t+273.15);return a.p()/1e5
    return np.exp(np.interp(t,bt[:end],np.log(bp[:end])))

def monophase(bar,T,liq=False):
    cible=bar*1e5
    if bar<=20:
        a.update(CP.PT_INPUTS,cible,T);return
    # Partir de la phase connue, suivre la racine stable en densité.
    rho=1400. if liq else 60.
    for _ in range(40):
        a.update(CP.DmassT_INPUTS,rho,T)
        dp=a.first_partial_deriv(CP.iP,CP.iDmass,CP.iT)
        if dp<=0:raise ValueError((T,bar,rho))
        if abs(a.p()-cible)<.001:return
        rho-=(a.p()-cible)/dp
    raise ValueError((T,bar))

# Propriétés monophasées : grille de vapeur et de fluide supercritique.
pg=np.r_[p,np.linspace(24.2,50,100)]
haute=[];a.specify_phase(CP.iphase_gas)
for bar in pg[len(p):]:
    bp,_,bt=branches[-1]
    t0=np.interp(bar,bp,bt)+273.15+.08 if bar<bp[-1] else crit.T+.3
    ligne=[]
    for T in np.linspace(t0,460,gaz.shape[1]):
        monophase(bar,T);ligne.append(etat())
    haute.append(ligne)
a.unspecify_phase()
gaz=np.concatenate([gaz,haute]);assert np.all(np.diff(gaz,axis=1)>0)

from matplotlib.lines import Line2D
plt.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans'})
ink='#132e44'; teal='#006f70'; red='#b3371c'; green='#006747'; muted='#425c71'
fr=lambda x:f'{x:g}'.replace('.',',')
# Coordonnées papier (mm depuis le coin inférieur gauche).
def planche():
    fig=plt.figure(figsize=(420/25.4,297/25.4))
    def mot(x,y,s,n=10,c=ink,b=False,ha='left',**kw):
        fig.text(x/420,y/297,s,fontsize=n,color=c,weight='bold' if b else 'normal',ha=ha,va='center',**kw)
    def trait(x,y,X,Y,c,lw=.7,ls='-'):
        fig.add_artist(Line2D([x/420,X/420],[y/297,Y/297],transform=fig.transFigure,color=c,lw=lw,ls=ls))
    mot(12,282,FLUIDE.split('.')[0],25,ink,True);trait(51,277,51,287,teal,2)
    mot(56,284,'Diagramme enthalpique',14,ink,True)
    for x,s,c,ls in [(136,'Saturation',ink,'-'),(176,'Titre massique x',teal,'-'),(228,'Température (°C)',red,'-'),(280,'Entropie (J/kg/K)',green,'--'),(332,'Volume massique (dm³/kg)',blue,'-.')]:
        trait(x,282,x+8,282,c,1.7,ls);mot(x+10,282,s,10,c,True)
    trait(12,273,408,273,ink,1)
    ax=fig.add_axes([34/420,34/297,352/420,220/297]);ax.set_yscale('log');ax.set(xlim=(100,540),ylim=(.5,50));ax.minorticks_off()
    press=[.5,.6,.7,.8,.9,1,1.2,1.4,1.6,1.8,2,2.5,3,3.5,4,4.5,5,6,7,8,9,10,12,14,16,18,20,25,30,35,40,45,50]
    ax.set_yticks(press,labels=list(map(fr,press)));ax.set_xticks(range(100,541,20));ax.set_xticks(range(102,540,2),minor=True)
    # Graduations de bord uniquement, sans ajouter de lignes à travers le dessin.
    mineures=np.unique(np.round(np.r_[np.arange(.5,1,.05),np.arange(1,5,.1),np.arange(5,10,.2),np.arange(10,20,.5),np.arange(20,50,1)],3))
    ax.set_yticks([v for v in mineures if v not in press],minor=True)
    ax.yaxis.set_minor_formatter(plt.NullFormatter())
    ax.tick_params(which='both',colors=ink,top=True,right=True,labelsize=10,pad=3,labeltop=True,labelright=True)
    ax.tick_params(which="major",length=5,width=.9)
    ax.tick_params(which="minor",length=2.6,width=.55)
    for sp in ax.spines.values():sp.set_color(ink)
    # Axes verticaux à 23 et 397 mm : échelles thermiques côté dessin.
    # Les bandes de lecture sont hors champ de pointage du diagramme.
    for side in ('left','right'):
        ax.spines[side].set_position(('outward',11*72/25.4))
        ax.spines[side].set_color(ink)
    ax.tick_params(axis='y',which='both',direction='out')
    for h_bord in ax.get_xlim():ax.axvline(h_bord,lw=.65,color=ink,zorder=4,clip_on=False)
    ax.set_axisbelow(True);ax.grid(axis='y',color='#95a6b1',lw=.5);ax.grid(axis='x',color='#a6b5be',lw=.47)
    for h in range(110,540,20):ax.axvline(h,color='#c7d2d9',lw=.35,zorder=0)
    for bar in [1,2,5,10,20]:ax.axhline(bar,color='#607887',lw=.76,zorder=1)
    mot(210,266,'Pression absolue  p  (bar)    /    Échelle logarithmique',10,ink,True,'center')
    mot(210,22,'Enthalpie massique  h  (kJ/kg)',11,ink,True,'center')
    for x,j,titre in [(29,0,'Bulle'),(391,-1,'Rosée')]:
        mot(34 if j==0 else 386,266,titre+' (°C)',9,teal,True,'center');mot(15 if j==0 else 405,266,'p (bar)',9,ink,True,'center')
        cote=1 if j==0 else -1
        trait(x-6*cote,34,x-6*cote,254,teal,.65)
        bp,bh,temps=branches[j]
        end=np.argmax(temps)+1
        assert np.all(np.diff(temps[:end])>0)
        for t in range(-75,96):
            if temps[0]<=t<=temps[end-1]:
                y=34+220*(np.interp(t,temps[:end],np.log(bp[:end]))-np.log(.5))/np.log(100)
                trait(x-6*cote,y,x-(3.6 if t%5==0 else 4.8)*cote,y,teal,.85 if t%5==0 else .4)
                if t%5==0:mot(x+cote*.55,y,str(t).replace('-','−'),8,teal,True,'center')
    def tag(h,y,s,c,n=10,angle=0):
        ax.text(h,y,s,ha='center',va='center',weight='bold',fontsize=n,color=c,rotation=angle,zorder=6,bbox=dict(fc='white',ec='none',pad=.65))
    for j in [0,-1]:
        bp,bh,_=branches[j]
        ax.plot(np.r_[bh,hc],np.r_[bp,pc],color=ink,lw=1.9,zorder=4)
    ax.scatter(hc,pc,s=28,facecolor=ink,edgecolor='white',lw=.7,zorder=8)
    mot(56,278,f'Point critique : {crit.T-273.15:.2f} °C  ·  {pc:.2f} bar abs.'.replace('.',',').replace('abs,','abs.'),9,teal,True)
    for q in TITRES:
        h=[np.interp(q,r[:,0],r[:,1]) for r in sat]
        hh,pp,_=suite(q).T
        assert abs(hh[0]-h[-1])<.03
        ax.plot(np.r_[h,hh[1:],hc],np.r_[p,pp[1:],pc],color=teal,lw=1 if q==.5 else .68)
        for y in [.54,12.1]:tag(np.interp(y,p,h),y,fr(q),teal)

    # Graduation à température fixée sur chaque branche, en mm sur le papier.
    # Les petits traits pointent vers la cloche sans relier les deux états.
    for j,q,direction in [(0,0,1),(-1,1,-1)]:
        bp,bh,temperatures=branches[j]
        for t in range(int(np.ceil(temperatures[0])),int(np.floor(temperatures.max()))+1):
            bar=limite(t,q)
            h=np.interp(np.log(bar),np.log(bp),bh)
            longueur=2.7 if t%10==0 else 1.85 if t%5==0 else .95
            ax.plot([h,h+direction*longueur/.8],[bar,bar],lw=1.15 if t%5==0 else .6,color=red,zorder=5,solid_capstyle='butt')
            if t%10==0:
                # Légère correction au bord supérieur pour ne pas toucher le cadre.
                y=bar
                ax.text(h+direction*4.2/.8,y,str(t).replace('-','−'),fontsize=9,weight='bold',color=red,ha='left' if j==0 else 'right',va='center',zorder=6,bbox=dict(fc='white',ec='none',pad=.2))

    # Couper les isothermes exactement aux points de bulle et de rosée.
    for t in TEMPERATURES:
        T=t+273.15
        pb,pr=limite(t,0),limite(t,1)
        for phase,lo,hi in [(CP.iphase_liquid,max(pb,.5),50),(CP.iphase_gas,.5,min(pr,50))]:
            if lo>=hi:continue
            a.specify_phase(phase)
            ps=np.geomspace(lo,hi,250); hs=[]
            for bar in ps:
                monophase(bar,T,phase==CP.iphase_liquid);hs.append(a.hmass()/1000-dh)
            a.unspecify_phase()
            assert np.max(np.abs(np.diff(hs)))<15, (t,phase)
            ax.plot(hs,ps,color=red,lw=.83)
            if phase==CP.iphase_liquid and hi/lo>1.2:tag(hs[-1],47.8,fr(t),red,9)

    # Valeurs dans la vapeur. Les isochores sont repérées près du bord droit.
    pris=[]
    for j,vals,c,style in [(3,VOLUMES,blue,'-.'),(1,TEMPERATURES,red,'-'),(2,ENTROPIES,green,'--')]:
        for v in vals:
            h=np.array([np.interp(v,r[:,j],r[:,0],left=np.nan,right=np.nan) for r in gaz])
            if j!=1:
                # Raccorder à la courbe de rosée ou au cadre droit.
                xx=list(h); yy=list(pg)
                for col in [0,-1]:
                    vals_b=gaz[:,col,j]
                    for k in np.flatnonzero((vals_b[1:]-v)*(vals_b[:-1]-v)<0):
                        f=(v-vals_b[k])/(vals_b[k+1]-vals_b[k]); y=pg[k]*(pg[k+1]/pg[k])**f
                        idx=np.searchsorted(yy,y); yy.insert(idx,y); xx.insert(idx,(1-f)*gaz[k,col,0]+f*gaz[k+1,col,0])
                ax.plot(xx,yy,color=c,lw=.88,ls=style)
            ids=np.flatnonzero((h[:len(p)]<533)&(h[:len(p)]>sat[:,-1,1]+5)&(p<29)&(p>.524))
            for k in sorted(ids,key=lambda i:abs(h[i]-528) if j==3 else abs(i-(0 if j==1 else 52))):
                # Tangente mesurée sur la feuille, après transformation logarithmique.
                angle=0.
                if j!=1:
                    valid=np.flatnonzero(np.isfinite(h[:len(p)])); u=valid[valid<k];w=valid[valid>k]
                    l=u[-1] if len(u) else k; r=w[0] if len(w) else k
                    angle=np.degrees(np.arctan2(220*np.log(p[r]/p[l])/np.log(100),.8*(h[r]-h[l])))
                    angle=(angle+90)%180-90
                xy=np.array([.8*h[k],220*np.log(p[k])/np.log(100)])
                if any(np.all(abs(xy-z)<[11,7]) for z in pris):continue
                pris.append(xy);tag(h[k],p[k],fr(v),c,9,angle);break
            else:
                if j!=1 or v>60:print('Non étiquetée',j,v)
    trait(12,16,408,16,ink,.7)
    mot(408,10,f'CoolProp {CP.__version__}  /  HEOS {FLUIDE}   ·   Référence IIR   ·   0,5 à 50 bar abs.   ·   Mise en forme A. Gibey',9,muted,False,'right')
    fig.savefig(Path(__file__).parent/'data/R454C.svg')
    fig.savefig(Path(__file__).parent/'data/R454C.pdf')
    plt.close(fig)
if __name__=='__main__':planche()