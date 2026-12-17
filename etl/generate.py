"""Reproducible synthetic data; never use as clinical evidence."""
import argparse
from datetime import datetime,timedelta
import numpy as np
import psycopg

def generate(n=10000,seed=42):
    r=np.random.default_rng(seed)
    tables={k:[] for k in ['patients','diagnoses','linacs','courses','plans','workflow','fractions','dose_metrics','qa_results','maintenance','patient_qa']}
    t=tables
    t['linacs']=[(i,f'LINAC-{i}') for i in range(1,7)]
    start=datetime(2021,1,1)
    for i in range(1,n+1):
        site=str(r.choice(['Prostate','Breast','Lung','Rectum','Brain','Spine']))
        tech=str(r.choice(['VMAT','IMRT','3DCRT','SBRT'],p=[.45,.25,.2,.1] if site in ['Lung','Brain','Spine'] else [.55,.25,.2,0]))
        dose,fx={'VMAT':(50,25),'IMRT':(60,30),'3DCRT':(20,5),'SBRT':(40,5)}[tech]
        volume=float(round(r.lognormal(4.5 if tech!='SBRT' else 3.3,.65),2)); mu=int(r.integers(200,500) if tech=='3DCRT' else r.integers(500,1500)); linac=int(r.integers(1,7)); redo=bool(r.random()<.15)
        sim=start+timedelta(days=int(r.integers(0,1780))); contour=sim+timedelta(hours=int(r.integers(12,72))); ps=contour+timedelta(hours=int(r.integers(2,48)))
        hours=max(1,float(r.normal({'VMAT':10,'IMRT':12,'3DCRT':3,'SBRT':16}[tech]+.015*volume+6*redo,2))); pf=ps+timedelta(hours=hours); approved=pf+timedelta(hours=12); ts=approved+timedelta(days=int(r.integers(1,5)))
        t['patients'].append((i,int(r.integers(1935,2005)))); t['diagnoses'].append((i,i,site)); t['courses'].append((i,i,dose,fx)); t['plans'].append((i,i,linac,tech,volume,mu,redo)); t['workflow'].append((i,sim,contour,ps,pf,approved,ts))
        day=ts
        for j in range(1,fx+1):
            while day.weekday()>=5: day+=timedelta(days=1)
            t['fractions'].append((i,j,day,round(dose/fx,4))); day+=timedelta(days=1)
        oar={'Prostate':'Rectum','Breast':'Heart','Lung':'Lung','Rectum':'Bladder','Brain':'Brainstem','Spine':'SpinalCord'}[site]
        for structure,metric,value,unit in [('PTV','D95',r.normal(97,2),'%Rx'),('PTV','D2',r.normal(105,2),'%Rx'),(oar,'Dmean',dose*min(.8,.08+.001*volume+r.uniform(0,.1)),'Gy')]: t['dose_metrics'].append((i,structure,metric,round(float(value),3),unit))
        if tech!='3DCRT': t['patient_qa'].append((i,round(float(np.clip(99-.002*mu+r.normal(0,.8),0,100)),2)))
    for l in range(1,7):
        for day in range(1826):
            date=(start+timedelta(days=day)).date()
            if date.weekday()>=5: continue
            for test,tol in [('output_deviation_pct',3),('symmetry_deviation_pct',2),('mlc_error_mm',1)]:
                val=float(r.normal(0,tol/6)+(day/1826*tol*.8 if l==3 else 0)+(tol*1.5 if r.random()<.005 else 0)); t['qa_results'].append((l,date,test,round(val,3),tol))
            if r.random()<.012: t['maintenance'].append((l,datetime.combine(date,datetime.min.time()),round(float(r.uniform(1,12)),2),'synthetic fault'))
    return t

def load(t):
    with psycopg.connect('') as conn:
        with conn.cursor() as cur:
            cur.execute('TRUNCATE patients,linacs RESTART IDENTITY CASCADE')
            for table,rows in t.items():
                columns={'qa_results':'(linac_id,measured_on,test,value,tolerance)','maintenance':'(linac_id,started_at,downtime_hours,reason)'}.get(table,'')
                with cur.copy(f'COPY {table} {columns} FROM STDIN') as copy:
                    for row in rows: copy.write_row(row)
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--patients',type=int,default=10000); p.add_argument('--seed',type=int,default=42); a=p.parse_args(); data=generate(a.patients,a.seed); load(data); print({k:len(v) for k,v in data.items()})
