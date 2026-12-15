import csv, os, json
D1='results/seeded_ga_iteration2/payload_clean_20261209_c6_2200'
D2='results/seeded_ga_iteration2/payload_clean_4400_20261209_c6'
p1=D1+'/validation_timeseries.csv'; p2=D2+'/validation_timeseries.csv'
if not (os.path.exists(p1) and os.path.exists(p2)):
    print('CSV MISSING',os.path.exists(p1),os.path.exists(p2)); raise SystemExit(2)
a=list(csv.DictReader(open(p1))); b=list(csv.DictReader(open(p2)))
print('rows',len(a),len(b)); print('last steps',a[-1]['step'],b[-1]['step'])
ks=('heatflux_avg_Wm2','heatflux_max_Wm2','drag_avg_N','lift_avg_N')
half=[r for r in b if int(r['step'])<=2200]
print('=== paired cores6: half2200 last3 vs full4400 last3 ===')
for k in ks:
    h=[float(r[k]) for r in half[-3:]]; f=[float(r[k]) for r in b[-3:]]; base=[float(r[k]) for r in a[-3:]]
    hm=sum(h)/3; fm=sum(f)/3; bm=sum(base)/3
    print(k,'D1_2200_last3=',bm,'D2_2200_last3=',hm,'D2_4400_last3=',fm,'rel_diff_4400_vs_2200_pct=',abs(fm-hm)/(abs(hm)+1e-30)*100)
print('=== standalone D1 vs D2-at-2200 reproduction check ===')
for k in ks:
    x=[float(r[k]) for r in a[-3:]]; y=[float(r[k]) for r in half[-3:]]
    print(k,'D1=',sum(x)/3,'D2_at2200=',sum(y)/3)
