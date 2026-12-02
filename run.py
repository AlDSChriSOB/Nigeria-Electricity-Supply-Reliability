import csv,json,html
from pathlib import Path
P=Path(__file__).resolve().parent
rows=list(csv.DictReader((P/'observations.csv').open()))
assert len(rows)==12 and len({r['disco'] for r in rows})==12
for r in rows:
 for q in ('q2','q3','q4'):
  x,a,v=(float(r[q+'_'+s]) for s in ('received','available','pct'))
  assert 0<=v<=101 and a>0 and abs(x/a*100-v)<.02
for q in ('q2','q3','q4'):
 for metric in ('received','available'):
  k=q+'_'+metric
  assert abs(sum(float(x[k]) for x in rows[:-1])-float(rows[-1][k]))<=.05
firms=list(csv.DictReader((P/'firm_outages.csv').open()))
assert [int(r['survey_year']) for r in firms]==[2007,2014,2025]
assert all(0<=float(x['IC.ELC.OUTG.ZS'])<=100 and 0<=float(x['IC.FRM.OUTG.ZS'])<=100 for x in firms)
latest_firm_rate=float(firms[-1]['IC.ELC.OUTG.ZS'])
rank=sorted(rows[:-1],key=lambda r:float(r['q4_pct']))
s={'survey_2025_firm_outage_pct':round(latest_firm_rate,2),'discos':len(rank),'quarter':'2025 Q4','national_pct':float(rows[-1]['q4_pct']),'previous_pct':float(rows[-1]['q3_pct']),'below_target':sum(float(r['q4_pct'])<95 for r in rank),'lowest':rank[0]['disco'],'lowest_pct':float(rank[0]['q4_pct'])}
(P/'summary.json').write_text(json.dumps(s,indent=2)+'\n')
trs=''.join('<tr><th scope="row">'+html.escape(r['disco'])+'</th>'+''.join(f'<td>{float(r[q]):.2f}%</td>' for q in ('q2_pct','q3_pct','q4_pct'))+f'<td>{float(r["q4_pct"])-float(r["q3_pct"]):+.2f} pp</td></tr>' for r in rank+[rows[-1]])
(P/'index.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Nigeria electricity offtake</title><style>body{{font:16px/1.55 system-ui;max-width:850px;margin:2rem auto;padding:0 1rem;background:#f0f5ee;color:#173826}}table{{border-collapse:collapse;width:100%;background:#fff}}th,td{{text-align:left;padding:.55rem;border-bottom:1px solid #ddd}}.table{{overflow:auto}}a{{color:#116747}}</style><main><h1>Nigeria electricity: DisCo offtake</h1><p>Historical regulator figures. {s['below_target']} of {s['discos']} DisCos were below the 95% comparison line in 2025 Q4. National offtake was {s['national_pct']:.2f}%, up from {s['previous_pct']:.2f}% in Q3. {s['lowest']} had the lowest offtake ratio in Q4 ({s['lowest_pct']:.2f}%).</p><p>Offtake is energy received divided by available contracted capacity at trading points. It does not measure premises-level outage duration, supply hours, electricity demand or business losses.</p><h2>Business survey context</h2><p>The 2025 World Bank Enterprise Survey reported that {latest_firm_rate:.1f}% of firms covered by the survey experienced electrical outages. This national survey cannot be linked to the 11 distribution companies from the public aggregates. The source-reported sales-loss series is included for transparency, not used to infer total cost.</p><p><a href="firm_outages.csv">Firm survey CSV</a> · <a href="https://data.worldbank.org/indicator/IC.ELC.OUTG.ZS?locations=NG">World Bank survey indicator</a></p><div class="table"><table><caption>Energy offtake performance by DisCo, ranked by Q4 ratio</caption><thead><tr><th>DisCo</th><th>Q2</th><th>Q3</th><th>Q4</th><th>Q4 vs Q3</th></tr></thead><tbody>{trs}</tbody></table></div><p><a href="observations.csv">Download data</a> · <a href="https://nerc.gov.ng/wp-content/uploads/2026/04/2025_Q4-Report.pdf#page=37">NERC report</a></p></main></html>''')
print(json.dumps(s))
