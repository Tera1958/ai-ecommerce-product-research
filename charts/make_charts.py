# -*- coding: utf-8 -*-
import json, re, os, statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.font_manager as fm

HERE=os.path.dirname(os.path.abspath(__file__))
DATA=os.path.join(HERE,'..','data')
OUT=HERE
FONT_CANDIDATES=['/System/Library/Fonts/Hiragino Sans GB.ttc',
  '/System/Library/Fonts/PingFang.ttc','/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc']
FONT=next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)
if FONT:
    fp=fm.FontProperties(fname=FONT)
    plt.rcParams['font.family']=fp.get_name()
plt.rcParams['axes.unicode_minus']=False
plt.rcParams['font.sans-serif']=[fp.get_name()]

NAVY='#1A2B4A'; MID='#52647D'; LIGHT='#8D9AAB'; PALE='#C9D0D9'
AMBER='#C8861A'; RED='#B84C3A'; GRID='#D8D8D8'; TXT='#252525'

def price(p):
    if not p: return None
    m=re.search(r'([0-9]+\.[0-9]+|[0-9]+)', p.replace(',',''))
    return float(m.group(1)) if m else None

def load(f):
    return json.load(open(os.path.join(DATA,f)))['products']

sn=load('search_snuffle_mat_large.json'); sm=load('search_self_moving_dog_toy.json'); pz=load('search_dog_puzzle_toy.json')
tracks=[('大型犬嗅闻垫',sn),('自动移动玩具',sm),('普通益智玩具',pz)]
labels=[t[0] for t in tracks]
med_price=[]; med_rev=[]; low_pct=[]
for _,items in tracks:
    pr=[price(x['price']) for x in items if price(x['price'])]
    rv=[x['reviews'] for x in items if isinstance(x['reviews'],(int,float))]
    med_price.append(statistics.median(pr))
    med_rev.append(statistics.median(rv))
    low=sum(1 for x in items if isinstance(x['reviews'],(int,float)) and x['reviews']<=600)
    low_pct.append(100*low/len(rv))

# ---- Chart 1: three-panel comparison ----
fig,axes=plt.subplots(1,3,figsize=(11,4.2),dpi=240)
colors=[NAVY,LIGHT,MID]
for ax,vals,title,fmt,unit in [
    (axes[0],med_price,'价格中位数（美元）','${:.0f}','$'),
    (axes[1],med_rev,'评论数中位数','{:,.0f}',''),
    (axes[2],low_pct,'低评论商品占比（≤600条）','{:.0f}%','')]:
    bars=ax.bar(labels,vals,color=colors,width=0.62,zorder=3)
    ax.set_title(title,fontproperties=fp,fontsize=11,color=TXT,pad=10)
    ax.grid(axis='y',color=GRID,lw=0.7,zorder=0)
    ax.set_xticks(range(3)); ax.set_xticklabels(labels,fontproperties=fp,fontsize=9,color=TXT)
    for s in ['top','right']: ax.spines[s].set_visible(False)
    for b,v in zip(bars,vals):
        ax.text(b.get_x()+b.get_width()/2,v+max(vals)*0.02,fmt.format(v),ha='center',va='bottom',fontproperties=fp,fontsize=9,color=TXT)
    ax.set_ylim(0,max(vals)*1.18)
plt.tight_layout()
fig.savefig(os.path.join(OUT,'chart1_track_compare.png'),bbox_inches='tight',facecolor='white')
plt.close(fig)

# ---- Chart 2: price x reviews scatter for snuffle ----
fig,ax=plt.subplots(figsize=(9,5.2),dpi=240)
xs=[];ys=[]
for x in sn:
    p=price(x['price']); r=x['reviews']
    if p and isinstance(r,(int,float)):
        xs.append(r); ys.append(p)
opp=[(r,p) for r,p in zip(xs,ys) if r<=600 and p>=26]
ax.scatter(xs,ys,s=46,color=MID,edgecolors='white',linewidths=0.6,zorder=3,label='其他在售商品')
ax.scatter([r for r,p in opp],[p for r,p in opp],s=64,color=AMBER,edgecolors='white',linewidths=0.7,zorder=4,label='低评论×高价格（机会区）')
# annotate key ASINs
def find(asin):
    for x in sn:
        if x['asin']==asin: return x['reviews'],price(x['price'])
yr,yp=find('B0CK87K3TT'); aw,ap=find('B07N1JYYCW')
ax.scatter([yr],[yp],s=90,color=RED,edgecolors='white',linewidths=0.8,zorder=5)
ax.annotate('YOPSI 低评论赢家\n514条 / $28.89',(yr,yp),xytext=(yr+900,yp+1.5),fontproperties=fp,fontsize=9,color=TXT,
            arrowprops=dict(arrowstyle='->',color=RED,lw=1))
ax.annotate('AWOOF 头部基础款\n约2.19万条 / $9.94（已饱和）',(aw,ap),xytext=(aw+2500,ap+5),fontproperties=fp,fontsize=9,color=TXT,
            arrowprops=dict(arrowstyle='->',color=MID,lw=1))
ax.axvline(600,color=PALE,lw=1.2,ls='--',zorder=1); ax.axhline(26,color=PALE,lw=1.2,ls='--',zorder=1)
ax.set_xlabel('评论数（条，作为累计销量与成熟度的代理指标）',fontproperties=fp,fontsize=10,color=TXT)
ax.set_ylabel('售价（美元）',fontproperties=fp,fontsize=10,color=TXT)
ax.grid(color=GRID,lw=0.7,zorder=0)
for s in ['top','right']: ax.spines[s].set_visible(False)
ax.legend(prop=fp,fontsize=9,frameon=False,loc='upper right')
ax.set_xlim(-800,23000); ax.set_ylim(0,48)
plt.tight_layout()
fig.savefig(os.path.join(OUT,'chart2_opportunity_scatter.png'),bbox_inches='tight',facecolor='white')
plt.close(fig)

# ---- Chart 3: agent collaboration flow ----
fig,ax=plt.subplots(figsize=(11,3.4),dpi=240)
ax.set_xlim(0,12); ax.set_ylim(0,4); ax.axis('off')
stages=[('需求验证','关键词/榜单批量取数'),('竞争分析','Listing与评论结构化'),('机会识别','三因子量化筛选'),
        ('供应链匹配','1688货源与MOQ核对'),('上架准备','Listing文案/关键词'),('视觉素材','主图/A+图片生成'),
        ('店铺运营','广告/流量/竞品/改价')]
w=1.5; gap=0.18; x=0.25; y=1.25
for i,(t,d) in enumerate(stages):
    box=FancyBboxPatch((x,y),w,1.5,boxstyle='round,pad=0.02,rounding_size=0.1',
                       fc=NAVY if i<4 else MID,ec='none',zorder=2)
    ax.add_patch(box)
    ax.text(x+w/2,y+1.02,t,ha='center',va='center',fontproperties=fp,fontsize=10,color='white')
    ax.text(x+w/2,y+0.5,d,ha='center',va='center',fontproperties=fp,fontsize=7.5,color='#E8ECF2')
    if i<len(stages)-1:
        ax.add_patch(FancyArrowPatch((x+w+0.02,y+0.75),(x+w+gap-0.02,y+0.75),arrowstyle='-|>',mutation_scale=13,color=AMBER,lw=1.4,zorder=3))
    x+=w+gap
ax.text(6,3.35,'Agent 承担批量取数、整理与反证；人类保留立项、下单与差异化的最终决策闸门',
        ha='center',va='center',fontproperties=fp,fontsize=10,color=TXT)
ax.text(6,0.45,'前四环节已在本次作业用公开数据真实跑通；后三环节为开店后可延展方向（本次不做广告/流量/盈利测算）',
        ha='center',va='center',fontproperties=fp,fontsize=8.5,color='#767676')
plt.tight_layout()
fig.savefig(os.path.join(OUT,'chart3_agent_flow.png'),bbox_inches='tight',facecolor='white')
plt.close(fig)
print('charts done')
for c in ['chart1_track_compare.png','chart2_opportunity_scatter.png','chart3_agent_flow.png']:
    p=os.path.join(OUT,c); print(c, os.path.getsize(p))
