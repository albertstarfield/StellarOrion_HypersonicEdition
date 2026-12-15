import csv,os
G75='results/seeded_ga_iteration2/payload_clean_4400_20261209_c6_grid075'
G75F='results/seeded_ga_iteration2/payload_clean_4400_20261209_c6_grid075_fnum_half'
ks=('heatflux_avg_Wm2','heatflux_max_Wm2','drag_avg_N','lift_avg_N')
def load(p):
    with open(p+'/validation_timeseries.csv') as f: return list(csv.DictReader(f))
def ml(rows,k,n=3,upto=None):
    r=rows if upto is None else [x for x in rows if int(x['step'])<=upto]
    vals=[float(x[k]) for x in r[-n:]]; return sum(vals)/len(vals)
def pct(a,b): return abs(b-a)/(abs(a)+1e-30)*100
def spread(rows,k,n=3):
    vals=[float(x[k]) for x in rows[-n:]]; m=sum(vals)/n; return (max(vals)-min(vals))/(abs(m)+1e-30)*100
a=load(G75); b=load(G75F); print('rows',len(a),len(b))
print('=== particle convergence at grid75 4400: fnum 3.5e19 -> half 1.75e19 (~2x Np), last3 ===')
for k in ks:
    x=ml(a,k); y=ml(b,k); print(f'{k:24s} fnum1x={x:.8g} fnum_half={y:.8g} rel_diff={pct(x,y):.4f}% scatter_half={spread(b,k):.4f}%')
    print('   meets5',pct(x,y)<5 and spread(b,k)<5,'meets10',pct(x,y)<10 and spread(b,k)<10)
print('=== temporal at fnum_half ===')
for k in ks:
    h=ml(b,k,upto=2200); f=ml(b,k); print(k,'2200→4400',pct(h,f),'scatter4400',spread(b,k))
print('=== raw peaks/final half ===')
for k in ks:
    vals=[float(r[k]) for r in b]; print(k,'peak',max(vals),'final',vals[-1])
for k in ('heat_load_jcm2','dsmc_surface_heat_load_jcm2'):
    print(k,'peak',max(float(r[k]) for r in b),'final',b[-1].get(k))
