"""Build an offline, static preview of the dashboard design from cleaned data."""
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT=Path(__file__).resolve().parents[1]
d=pd.read_csv(ROOT/'data/clean/FactHourly.csv',parse_dates=['Timestamp'])
teal='#096d72'; navy='#142d35'; muted='#576a71'; bg='#f1f5f3'; white='#ffffff'; line='#dce4e2'; copper='#b45535'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':navy,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'axes.spines.top':False,'axes.spines.right':False})
f=plt.figure(figsize=(15,10.2),dpi=140,facecolor=bg)
def panel(x,y,w,h,fc=white,ec=line,rad=.009):
    f.add_artist(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0.004,rounding_size={rad}',transform=f.transFigure,fc=fc,ec=ec,lw=1,zorder=0))
def txt(x,y,s,size=11,weight='normal',color=navy,**kw):
    f.text(x,y,s,fontsize=size,fontweight=weight,color=color,**kw)
panel(.032,.86,.936,.112,navy,navy)
txt(.05,.94,'ENVIRONMENTAL MONITORING INTELLIGENCE',10,'bold','#a4c6c2')
txt(.05,.902,'Beijing air quality',28,'bold',white)
txt(.05,.877,'Hourly PM2.5 concentration & monitoring coverage',12,'normal','#cae0dd')
txt(.80,.931,'HISTORICAL STUDY',9,'bold','#a4c6c2');txt(.80,.902,'2010 — 2014',18,'bold',white);txt(.80,.877,'US Embassy monitor',10,'normal','#cae0dd')
panel(.032,.795,.936,.046)
for x,lab in zip([.052,.27,.48,.69],['Year: All years   ▾','Season: All seasons   ▾','Wind: All categories   ▾','43,824 recorded hourly slots']):
    txt(x,.813,lab,10,'bold',muted)
p=d.PM25;n=p.count();N=len(p)
cards=[('AVERAGE PM2.5',f'{p.mean():.1f} µg/m³','Observed hourly readings'),('MEDIAN PM2.5',f'{p.median():.1f} µg/m³','Typical observed hour'),('MONITORING COVERAGE',f'{n/N*100:.1f}%','41,757 observed · 2,067 missing'),('HIGH-READING SHARE',f'{(p>=221).sum()/n*100:.1f}%','4,205 readings ≥221 µg/m³')]
for i,(label,value,detail) in enumerate(cards):
    x=.032+i*.239
    panel(x,.673,.219,.101)
    f.add_artist(plt.Line2D([x+.008,x+.211],[.771,.771],transform=f.transFigure,color=copper if i==3 else teal,lw=3))
    txt(x+.013,.746,label,9,'bold',muted);txt(x+.013,.706,value,23,'bold');txt(x+.013,.685,detail,9,'normal',muted)
# Panels: two rows, two columns
for x,y,w,h in [( .032,.372,.54,.285),(.589,.372,.379,.285),(.032,.072,.54,.285),(.589,.072,.379,.285)]:panel(x,y,w,h)
txt(.052,.625,'Monthly concentration',15,'bold');txt(.052,.605,'Mean of observed hours, µg/m³',10,'normal',muted)
a=f.add_axes([.075,.405,.475,.175]); mg=d.groupby(d.Timestamp.dt.to_period('M')).PM25.mean()
a.plot(np.arange(len(mg)),mg,color=teal,lw=2,marker='o',ms=2.6);a.set_xticks([0,12,24,36,48],['2010','2011','2012','2013','2014']);a.set_ylim(0,225);a.set_yticks([0,50,100,150,200]);a.grid(axis='y',color=line);a.spines[['left','bottom']].set_color(line)
txt(.61,.625,'Concentration by wind category',15,'bold');txt(.61,.605,'Observed mean, µg/m³ · sample count',10,'normal',muted)
a=f.add_axes([.648,.411,.264,.171]);wg=d.groupby('WindCode').PM25.agg(['mean','count']).reindex(['NE','NW','SE','CV']);a.barh(wg.index,wg['mean'],color=teal,height=.45);a.invert_yaxis();a.set_xlim(0,166);a.set_xticks([]);a.spines[['bottom','left']].set_visible(False)
for i,(_,r) in enumerate(wg.iterrows()):a.text(r['mean']+3,i,f"{r['mean']:.1f} · {r['count']:,.0f} h",va='center',fontsize=9)
txt(.61,.385,'Wind categories are descriptive, not causal.',9,'normal',muted)
txt(.052,.325,'Time-of-day pattern',15,'bold');txt(.052,.305,'Mean PM2.5 by source clock hour, µg/m³',10,'normal',muted)
a=f.add_axes([.075,.107,.475,.175]);hg=d.groupby('Hour').PM25.mean();a.plot(hg.index,hg,color=teal,lw=2,marker='o',ms=3);a.set_xticks([0,4,8,12,16,20,23],['00:00','04:00','08:00','12:00','16:00','20:00','23:00']);a.set_ylim(0,125);a.set_yticks([0,25,50,75,100,125]);a.grid(axis='y',color=line);a.spines[['left','bottom']].set_color(line)
txt(.61,.325,'Monitoring coverage by year',15,'bold');txt(.61,.305,'Observed hours / recorded hourly slots',10,'normal',muted)
a=f.add_axes([.655,.115,.247,.17]);cg=d.groupby(d.Timestamp.dt.year).PM25.agg(['count','size']);cov=cg['count']/cg['size']*100;a.barh(cg.index.astype(str),cov,color='#7caca1',height=.45);a.invert_yaxis();a.set_xlim(0,115);a.set_xticks([]);a.spines[['bottom','left']].set_visible(False)
for i,v in enumerate(cov):a.text(v+2,i,f'{v:.1f}%',va='center',fontsize=10)
txt(.61,.085,'Missing PM2.5 is never treated as zero.',9,'normal',muted)
txt(.035,.040,'Source: Chen (2015), UCI Beijing PM2.5 · CC BY 4.0 · Historical descriptive threshold, not a health or regulatory standard.',9,'normal',muted)
txt(.035,.022,'Static preview of full-scope dashboard · interactive filters and dynamic findings in index.html',9,'normal',muted)
f.savefig(ROOT/'preview.png',dpi=140,facecolor=bg);plt.close(f)
