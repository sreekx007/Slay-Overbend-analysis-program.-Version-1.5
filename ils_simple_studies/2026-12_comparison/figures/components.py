import sys, warnings
REPO='/home/user/Slay-Overbend-analysis-program.-Version-1.5'
for p in (REPO+'/rebuild', REPO, REPO+'/tools'): sys.path.insert(0,p)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import compare_ils_simple as C
OUT='/tmp/claude-0/s/513509369360/scratchpad/fig/'
D=C.D; R=D/2
cases=C.load_cases()
INK='#222222'; GREY='#8a8a8a'; BLUE='#2f6fd1'; FILLP='#d9d9d9'; FILLB='#9fbcea'; FILLS='#e9eef7'
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans'})

def contact(ils, n=3000):
    lo,hi=ils.extent; xs=[lo+(hi-lo)*i/(n-1) for i in range(n)]
    ys=[]
    for x in xs:
        c=ils.assembly.contact_at(x); ys.append((c.y if c is not None else R)/D)
    return [x/D for x in xs], ys

def pipe(ax, x0, x1, label=True):
    ax.fill_between([x0,x1],[-0.5,-0.5],[0.5,0.5],color=FILLP,lw=0,zorder=1)
    ax.plot([x0,x1],[0.5,0.5],color=INK,lw=0.8,zorder=2); ax.plot([x0,x1],[-0.5,-0.5],color=INK,lw=0.8,zorder=2)
    ax.plot([x0,x1],[0,0],color=GREY,lw=0.5,ls=(0,(6,3)),zorder=2)
    if label: ax.text(x0+0.3,0.0,'pipe 406.4 x 21 mm',va='center',fontsize=7,color='#444444',zorder=6,
                      bbox=dict(fc=FILLP,ec='none',pad=0.4))

def dim(ax, x0, x1, y, text, above=True):
    ax.annotate('',xy=(x0,y),xytext=(x1,y),arrowprops=dict(arrowstyle='<->',color=BLUE,lw=0.9,shrinkA=0,shrinkB=0))
    ax.text((x0+x1)/2, y+(0.18 if above else -0.18), text, ha='center', va='bottom' if above else 'top', color=BLUE, fontsize=8.5)

def vdim(ax, x, y0, y1, text, side='right'):
    ax.annotate('',xy=(x,y0),xytext=(x,y1),arrowprops=dict(arrowstyle='<->',color=BLUE,lw=0.9,shrinkA=0,shrinkB=0))
    ax.text(x+(0.25 if side=='right' else -0.25),(y0+y1)/2,text,ha='left' if side=='right' else 'right',va='center',color=BLUE,fontsize=8.5,
            zorder=7,bbox=dict(fc='white',ec='none',pad=0.3))

def finish(ax, title, xl, yl):
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal')
    ax.set_title(title, loc='left', fontsize=10, fontweight='bold', color=INK)
    for s in ('top','right'): ax.spines[s].set_visible(False)
    ax.set_xlabel('x from component centre, D  (positive toward the vessel)', fontsize=8, color='#444444')
    ax.set_ylabel('height, D', fontsize=8, color='#444444')
    ax.tick_params(labelsize=7.5, colors='#555555')

def simple_side(ax, sm, eq, xl):
    pipe(ax, *xl, label=False)
    hb=eq['L_body_m']/D/2
    ax.fill_between([-hb,hb],[-0.5,-0.5],[0.5,0.5],color=FILLB,lw=0,zorder=2)
    ax.plot([-hb,-hb],[-0.5,0.5],color=BLUE,lw=0.8,zorder=3); ax.plot([hb,hb],[-0.5,0.5],color=BLUE,lw=0.8,zorder=3)
    ax.text(0,0,f"body: pipe section, elastic\nE = {eq['E_equiv_GPa']:.0f} GPa, EI/EIp = {eq['EI_ratio']:.2f}",
            ha='center',va='center',fontsize=7,linespacing=1.1,color='#0b2a5c',zorder=4)
    dim(ax,-hb,hb,1.0,f"L_body = {2*hb:.2f} D")
    if sm.has_shroud:
        xs,ys=contact(sm.ils); lifted=[(x,-y) for x,y in zip(xs,ys) if y>0.5+1e-4]
        if lifted:
            px=[t[0] for t in lifted]; py=[t[1] for t in lifted]
            ax.fill_between(px,py,[-0.5]*len(px),color=FILLS,lw=0,zorder=1.5)
            ax.plot(px,py,color=BLUE,lw=1.4,zorder=3)
            from slay.define.simplify import contact_profile
            cp=contact_profile(sm.ils); V=cp.V/D; L1=cp.L1/D; L2=cp.L2/D
            vdim(ax, L1/2+L2+0.6, 0, -V, f"V = {V:.2f} D", side='right')
            ax.plot([L1/2+L2, L1/2+L2+0.8],[-V,-V],color=BLUE,lw=0.5,ls=':')
            dim(ax,-L1/2,L1/2,-V-0.55,f"L1 = {L1:.2f} D",above=False)
            if L2>0.05: dim(ax,L1/2,L1/2+L2,-V-0.55-0.85,f"L2 = {L2:.2f} D",above=False)
            else: ax.text(L1/2+1.2,-0.95,'L2 = 0.1 mm (a step)',fontsize=8,color=BLUE)
            ax.text(0,-(0.5+V)/2 if V>0.9 else -V-0.22,'shroud (contact only)',ha='center',va='center' if V>0.9 else 'top',fontsize=7.5,color=BLUE)
    else:
        ax.text(0,-1.0,'no shroud: the component lifts nothing',ha='center',fontsize=8,color=BLUE)

def figure(cid, draw_actual, xl, yl_a, yl_s, fname, title_a):
    c=cases[cid]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        ils=C.build_actual(c); sm,eq=C.reduce(c,ils)
    W=10; sc=W*0.78/(xl[1]-xl[0])
    fig,(a1,a2)=plt.subplots(2,1,figsize=(W, 1.6+sc*((yl_a[1]-yl_a[0])+(yl_s[1]-yl_s[0]))),
                             gridspec_kw=dict(height_ratios=[yl_a[1]-yl_a[0], yl_s[1]-yl_s[0]]))
    draw_actual(a1, c, ils, xl)
    finish(a1, title_a, xl, yl_a)
    simple_side(a2, sm, eq, xl)
    finish(a2, f"ILS-SIMPLE stand-in, reduced from that component ({eq['method']})", xl, yl_s)
    fig.tight_layout(h_pad=2.2); fig.savefig(OUT+fname, dpi=170, bbox_inches='tight', pad_inches=0.08); plt.close(fig); print(fname)

def num(c,k): return float(c[k])

def draw_tp(ax,c,ils,xl):
    pipe(ax,*xl)
    hl=num(c,'L_comp_D')/2; t=num(c,'t_comp_mm'); odc=(406.4+2*(t-21))/406.4
    ax.fill_between([-hl,hl],[-odc/2]*2,[odc/2]*2,color='#bdbdbd',lw=0,zorder=2)
    ax.plot([-hl,hl,hl,-hl,-hl],[odc/2,odc/2,-odc/2,-odc/2,odc/2],color=INK,lw=1.0,zorder=3)
    ax.text(0,0,f"GD-TP body, t_comp = {t:.0f} mm",ha='center',va='center',fontsize=7.5,zorder=4)
    dim(ax,-hl,hl,odc/2+0.45,f"L_comp = {2*hl:.0f} D")
    vdim(ax,hl+0.7,-odc/2,odc/2,f"OD_comp = {odc*406.4:.1f} mm")
    ax.annotate('section steps at each end',xy=(-hl,-odc/2),xytext=(-hl-6,-1.3),fontsize=7.5,color=INK,
                arrowprops=dict(arrowstyle='->',lw=0.6,color=INK))
    ax.text(hl-0.2,-odc/2-0.15,'roller bears on the thick wall',ha='right',va='top',fontsize=7.5,color='#444444')

def draw_shtp(ax,c,ils,xl):
    pipe(ax,*xl)
    xs,ys=contact(ils); lifted=[(x,-y) for x,y in zip(xs,ys) if y>0.5+1e-4]
    px=[t[0] for t in lifted]; py=[t[1] for t in lifted]
    ax.fill_between(px,py,[-0.5]*len(px),color='#ececec',lw=0,zorder=1.5); ax.plot(px,py,color=INK,lw=1.4,zorder=3)
    hl=num(c,'L_comp_D')/2; t=num(c,'t_comp_mm'); odc=(406.4+2*(t-21))/406.4
    ax.fill_between([-hl,hl],[-odc/2]*2,[odc/2]*2,color='#bdbdbd',lw=0,zorder=2)
    ax.plot([-hl,hl,hl,-hl,-hl],[odc/2,odc/2,-odc/2,-odc/2,odc/2],color=INK,lw=1.0,zorder=3)
    ax.text(0,0,f"GD-TP body, t_comp = {t:.0f} mm",ha='center',va='center',fontsize=7.5,zorder=4)
    dim(ax,-hl,hl,odc/2+0.45,f"L_comp = {2*hl:.0f} D")
    V=num(c,'V_D'); L1=num(c,'L1_D'); L2=num(c,'L2_D')
    vdim(ax,L1/2+L2+0.6,0,-V,f"V = {V:.2f} D")
    ax.plot([L1/2+L2,L1/2+L2+0.8],[-V,-V],color=BLUE,lw=0.5,ls=':')
    dim(ax,-L1/2,L1/2,-V-0.55,f"L1 = {L1:.0f} D",above=False)
    dim(ax,L1/2,L1/2+L2,-V-1.4,f"L2 = {L2:.1f} D",above=False)
    ax.text(0,-(0.5+V)/2-0.05,'GD-SH shroud: takes all roller contact',ha='center',va='center',fontsize=7.5,color=INK)

def draw_east(ax,c,ils,xl):
    pipe(ax,*xl)
    Lt=num(c,'L_top_D'); pc=num(c,'P_c1_D'); u=1.5; h=4.0     # P_vt = 1.5 D above C/L, H_top = 4 D (archetype defaults)
    ax.add_patch(plt.Rectangle((-Lt/2,u),Lt,h,fill=False,ec=INK,lw=1.6,zorder=3))
    ax.text(0,u+h/2,f"GD-ST portal frame, members kT = {num(c,'kT'):g} x pipe element",ha='center',va='center',fontsize=8)
    for s in (-1,1):
        ax.plot([s*pc/2]*2,[0.5,u],color=INK,lw=2.0,zorder=3)
        ax.plot(s*pc/2,0.5,marker='s',ms=5,color=INK,zorder=4)
    ax.text(pc/2+0.3,1.0,'F connector',fontsize=7.5,va='center')
    dim(ax,-pc/2,pc/2,-0.8,f"P_c1 = {pc:.0f} D",above=False)
    dim(ax,-Lt/2,Lt/2,u+h+0.35,f"L_top = {Lt:.0f} D")
    vdim(ax,Lt/2+0.6,u,u+h,'H_top = 4 D')
    vdim(ax,Lt/2+0.6,0,u,'P_vt = 1.5 D (frame underside above C/L)')
    ax.text(-Lt/2,-1.4,'roller bears on the plain pipe: no lift',ha='left',fontsize=7.5,color='#444444')

def draw_easb(ax,c,ils,xl):
    pipe(ax,*xl)
    pc=num(c,'P_c1_D'); P1=num(c,'P_l1_D'); P2=num(c,'P_l2_D'); Pv=num(c,'P_v_D'); top=1.5
    xs,ys=contact(ils); lifted=[(x,-y) for x,y in zip(xs,ys) if y>0.5+1e-4]
    px=[t[0] for t in lifted]; py=[t[1] for t in lifted]
    ax.fill_between(px,py,[-0.5]*len(px),color='#ececec',lw=0,zorder=1.5)
    ax.plot(px,py,color=INK,lw=1.8,zorder=3)
    e=P1/2+P2
    for s_ in (-1,1):
        ax.plot([s_*px[-1] if s_>0 else px[0], s_*e],[-0.5,0],color=INK,lw=1.0,ls='--',zorder=3)
        ax.plot([s_*e,s_*e],[0,top],color=INK,lw=1.0,ls='--',zorder=3)
        ax.plot(s_*pc/2,0.5,marker='s',ms=6,color=INK,zorder=5)
        ax.plot([s_*pc/2]*2,[0.5,top],color=INK,lw=2.0,zorder=4)
    ax.plot([-e,e],[top,top],color=INK,lw=1.0,ls='--',zorder=3)
    ax.text(pc/2+0.3,1.0,'F connector',fontsize=7.5,va='center')
    dim(ax,-pc/2,pc/2,1.9,f"P_c1 = {pc:.0f} D")
    ov=(P1-pc)/2
    if ov>0.01:
        dim(ax,-P1/2,-pc/2,-1.05,f"overhang {ov:.1f} D",above=False)
    vdim(ax,e+0.7,0,-Pv,f"P_v = {Pv:.1f} D")
    ax.plot([P1/2,e+0.9],[-Pv,-Pv],color=BLUE,lw=0.5,ls=':')
    dim(ax,-P1/2,P1/2,-Pv-0.55,f"P_l1 = {P1:.0f} D",above=False)
    dim(ax,P1/2,e,-Pv-1.4,f"P_l2 = {P2:.1f} D",above=False)
    ax.text(1.0,-Pv+0.35,f"GD-SB base, members kB = {num(c,'kB'):g} x pipe element",ha='center',fontsize=7.5)
    ax.text(-e,top+0.12,'outline: schematic',ha='left',va='bottom',fontsize=7,color='#555555')
    ax.text(-P1/2-0.2,-Pv-0.1,'contact surface (measured)',ha='right',va='top',fontsize=7,color=INK)

figure('TP2-A',draw_tp,(-12,12),(-1.8,1.6),(-1.6,1.6),'comp_TP.png','Actual component: GD-TP thick pipe body (case TP2)')
figure('SH3-A',draw_shtp,(-12,12),(-3.6,1.6),(-3.6,1.6),'comp_SHTP.png','Actual component: GD-TP inside a GD-SH shroud (case SH3)')
figure('ST2-A',draw_east,(-14,14),(-1.8,6.4),(-1.6,1.6),'comp_EAST.png','Actual component: EA-ST top structure, F2 connection (case ST2)')
figure('SB3-A',draw_easb,(-14,14),(-4.0,2.6),(-4.2,1.6),'comp_EASB.png','Actual component: EA-SB base structure, F2 connection (case SB3)')
