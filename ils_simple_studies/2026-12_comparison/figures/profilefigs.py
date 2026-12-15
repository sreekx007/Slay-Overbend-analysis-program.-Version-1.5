import json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
F='/tmp/claude-0/s/513509369360/scratchpad/fig/'
INK='#333333'; BLUE='#2f6fd1'
plt.rcParams.update({'font.size':8.5,'font.family':'DejaVu Sans'})
NAMES={'TP':'GD-TP','SHTP':'GD-TP + GD-SH','EAST':'EA-ST','EASB':'EA-SB'}
def load(c): return json.load(open(F+f'prof_{c}.json'))
def peak(series, half=None):
    pts=[t for t in series if half is None or abs(t[0])>=half-1e-9]
    return max(pts,key=lambda t:t[1])
def panel(ax, d, key, unit, outside):
    a,s=d['actual'][key], d['simple'][key]; h=d['actual']['half']
    xl=(-(h+22), h+14)
    ax.axvspan(-h,h,color='#e8e8e8',lw=0,zorder=0)
    ax.text(0,1.0,'excluded: stiffened span' if outside else 'component span',transform=ax.get_xaxis_transform(),
            ha='center',va='top',fontsize=7,color='#666666')
    for ser,col,lab,lw in ((a,INK,'actual component',1.4),(s,BLUE,'ILS-SIMPLE',1.4)):
        xs=[t[0] for t in ser if xl[0]<=t[0]<=xl[1]]; ys=[t[1] for t in ser if xl[0]<=t[0]<=xl[1]]
        ax.plot(xs,ys,color=col,lw=lw,label=lab,drawstyle='steps-mid')
    pa=peak(a,h if outside else None); ps=peak(s,h if outside else None)
    ax.plot(*pa,marker='^',ms=8,color=INK,zorder=5); ax.plot(*ps,marker='o',ms=6,color=BLUE,zorder=6)
    fmt=(lambda v:f'{v:.3f}%') if unit=='%' else (lambda v:f'{v:,.0f} kN·m')
    ymax=max(pa[1],ps[1])
    far = pa[0] < xl[0]+ (xl[1]-xl[0])*0.5
    tx = xl[1]-1 if far else xl[0]+1; ha='right' if far else 'left'
    bb=dict(fc='white',ec='none',pad=0.6,alpha=0.92)
    ax.annotate(f'actual peak {fmt(pa[1])} at {pa[0]:+.1f} D',xy=pa,xytext=(tx,ymax*1.40),ha=ha,va='center',fontsize=7.5,color=INK,
                bbox=bb,zorder=8,arrowprops=dict(arrowstyle='-',lw=0.6,color=INK))
    ax.annotate(f'ILS-SIMPLE peak {fmt(ps[1])} at {ps[0]:+.1f} D',xy=ps,xytext=(tx,ymax*1.27),ha=ha,va='center',fontsize=7.5,color=BLUE,
                bbox=bb,zorder=8,arrowprops=dict(arrowstyle='-',lw=0.6,color=BLUE))
    allmax=max(t[1] for ser in (a,s) for t in ser if xl[0]<=t[0]<=xl[1])
    ax.set_xlim(*xl); ax.set_ylim(0,max(ymax*1.5,allmax*1.06))
    ax.set_xlabel('x from component centre, D  (negative = catenary side)',fontsize=7.5,color='#444444')
    ax.set_ylabel('peak strain over passage, %' if unit=='%' else 'peak moment over passage, kN·m',fontsize=7.5,color='#444444')
    for sp in ('top','right'): ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7,colors='#555555'); ax.grid(axis='y',color='#eeeeee',lw=0.6)
def fig(cases, fname):
    n=len(cases); f,axs=plt.subplots(n,2,figsize=(11,3.0*n),squeeze=False)
    for i,c in enumerate(cases):
        d=load(c)
        rows={json.loads(l)['case_id']:json.loads(l) for k in range(4) for l in open(f'/home/user/Slay-Overbend-analysis-program.-Version-1.5/ils_simple_studies/2026-12_comparison/runs/compare_runs.shard{k}.jsonl')}
        r=rows[c]
        panel(axs[i][0],d,'strain','%',False); panel(axs[i][1],d,'moment','kNm',True)
        axs[i][0].set_title(f"{c}: {NAMES[d['family']]}, R {float(d['R']):.0f} m, {float(d['T']):.0f} MT  -  peak strain {r['delta_strain_pct']:+.1f}%",
                            loc='left',fontsize=9,fontweight='bold',color='#222222')
        axs[i][1].set_title(f"pipeline moment outside the stiffened span  -  {r['delta_moment_pct']:+.1f}%",loc='left',fontsize=9,fontweight='bold',color='#222222')
    axs[0][0].legend(loc='upper left',fontsize=7.5,frameon=False,bbox_to_anchor=(0,0.80))
    f.tight_layout(h_pad=2.0); f.savefig(F+fname,dpi=160,bbox_inches='tight',pad_inches=0.08); plt.close(f); print(fname)
fig(['TP2-A','TP5-A'],'res_TP.png')
fig(['SH3-A'],'res_SHTP.png')
fig(['ST4-A','ST4-C'],'res_EAST.png')
fig(['SB2-A','SB3-A','SB5-A'],'res_EASB.png')
