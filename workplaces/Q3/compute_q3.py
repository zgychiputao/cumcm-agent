from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter, find_peaks
from scipy.optimize import least_squares
from scipy.stats import normaltest

ROOT = Path(__file__).resolve().parent
DATA = Path(r"C:\Users\15389\Documents\cumcm-agent\data")
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

# Mean mid-IR refractive indices used because the attachments contain no optical constants.
# Effective phase curvature below absorbs smooth dispersion.
META = {
    "附件1.xlsx": ("SiC", 10.0, 2.60),
    "附件2.xlsx": ("SiC", 15.0, 2.60),
    "附件3.xlsx": ("Si", 10.0, 3.42),
    "附件4.xlsx": ("Si", 15.0, 3.42),
}

def metrics(y, yh, p):
    e = y-yh; n=len(y); sse=float(e@e); sst=float(((y-y.mean())**2).sum())
    r2=1-sse/sst
    return {"rmse": float(np.sqrt(sse/n)), "mae": float(np.mean(abs(e))),
            "r2": float(r2), "adjusted_r2": float(1-(1-r2)*(n-1)/(n-p-1)),
            "residual_mean": float(e.mean()), "residual_variance": float(e.var(ddof=1)),
            "residual_std": float(e.std(ddof=1)), "bic": float(n*np.log(sse/n)+p*np.log(n))}

def fit_one(path, material, angle, nref):
    raw=pd.read_excel(path).iloc[:,:2].apply(pd.to_numeric, errors="coerce").dropna()
    x=raw.iloc[:,0].to_numpy(float); y=raw.iloc[:,1].to_numpy(float)/100
    # Remove instrument's leading zero and use the comparatively stable, transparent band.
    mask=(x>=1200)&(x<=4000)&(y>0); x=x[mask]; y=y[mask]
    # Light smoothing only (roughly 5 cm^-1), far narrower than fringe periods.
    ys=savgol_filter(y, 11, 3)
    xc=(x-x.mean())/1000
    trend=savgol_filter(ys, min(len(ys)//2*2-1,1001), 2)
    z=ys-trend
    dx=np.median(np.diff(x)); freq=np.fft.rfftfreq(len(x),dx); amp=abs(np.fft.rfft(z-z.mean()))
    valid=(freq>0.001)&(freq<0.2); f0=freq[valid][np.argmax(amp[valid])]
    theta=np.arcsin(np.sin(np.deg2rad(angle))/nref); d0=f0/(2*nref*np.cos(theta)*1e-4)
    # baseline cubic; phase = phase0 + k*x + smooth quadratic dispersion term
    def pred(par, multi):
        b=par[:4]; phase=par[4]+par[5]*(x-x.mean())+par[6]*xc**2
        c=np.cos(phase)
        wave=(c-par[8])/(1+par[8]**2-2*par[8]*c) if multi else c
        return b[0]+b[1]*xc+b[2]*xc**2+b[3]*xc**3+par[7]*wave
    b0=np.polyfit(xc,ys,3)[::-1]
    k0=2*np.pi*f0
    p0=np.r_[b0,0,k0,0,max(np.std(z)*1.4,.005),0]
    lo=np.array([-2,-2,-2,-2,-2*np.pi,k0*.7,-10,-2,0.0]); hi=np.array([2,2,2,2,2*np.pi,k0*1.3,10,2,.90])
    fits={}
    for name,multi in [("two_beam",False),("multi_beam",True)]:
        res=least_squares(lambda p: pred(p,multi)-ys,p0,bounds=(lo,hi),max_nfev=3000)
        yh=pred(res.x,multi); met=metrics(ys,yh,8+(1 if multi else 0))
        k=res.x[5]; thick=(k/(2*np.pi))/(2*nref*np.cos(theta)*1e-4)
        fits[name]={"thickness_um":float(thick),"metrics":met,"q_effective":float(res.x[8]) if multi else 0.0,
                    "params":res.x.tolist(),"prediction":yh,"residual":ys-yh}
    m2=fits['two_beam']['metrics']; mm=fits['multi_beam']['metrics']; q=fits['multi_beam']['q_effective']
    improve=(m2['rmse']-mm['rmse'])/m2['rmse']
    significant=bool(improve>=.02 and mm['bic']<m2['bic'] and q>=.03)
    chosen='multi_beam' if significant else 'two_beam'
    # initial-value sensitivity: seven starts spanning +/-5% in thickness/frequency.
    sens=[]
    for fac in np.linspace(.95,1.05,7):
        ps=p0.copy(); ps[5]=k0*fac
        res=least_squares(lambda p: pred(p,chosen=='multi_beam')-ys,ps,bounds=(lo,hi),max_nfev=2000)
        sens.append(float((res.x[5]/(2*np.pi))/(2*nref*np.cos(theta)*1e-4)))
    normal_p=float(normaltest(fits[chosen]['residual']).pvalue)
    # Fresnel top-interface condition; bottom contrast cannot be identified from supplied files.
    rs=(np.cos(np.deg2rad(angle))-nref*np.cos(theta))/(np.cos(np.deg2rad(angle))+nref*np.cos(theta))
    rp=(nref*np.cos(np.deg2rad(angle))-np.cos(theta))/(nref*np.cos(np.deg2rad(angle))+np.cos(theta))
    r1=float((rs*rs+rp*rp)/2)
    fig,ax=plt.subplots(2,1,figsize=(10,7),sharex=True)
    ax[0].plot(x,y[mask[mask]] if False else ys,color='k',lw=.7,label='smoothed data')
    ax[0].plot(x,fits['two_beam']['prediction'],lw=1,label='two-beam')
    ax[0].plot(x,fits['multi_beam']['prediction'],lw=1,label='multi-beam'); ax[0].legend(); ax[0].set_ylabel('Reflectance')
    ax[1].plot(x,fits['two_beam']['residual'],lw=.6,label='two-beam residual')
    ax[1].plot(x,fits['multi_beam']['residual'],lw=.6,label='multi-beam residual'); ax[1].axhline(0,color='k',lw=.5)
    ax[1].legend(); ax[1].set_xlabel('Wavenumber (cm$^{-1}$)'); ax[1].set_ylabel('Residual')
    fig.tight_layout(); fp=OUT/(path.stem+'_fit_residual.png'); fig.savefig(fp,dpi=180); plt.close(fig)
    pd.DataFrame({'wavenumber_cm-1':x,'reflectance_smoothed':ys,'two_beam_fit':fits['two_beam']['prediction'],
                  'multi_beam_fit':fits['multi_beam']['prediction'],'two_beam_residual':fits['two_beam']['residual'],
                  'multi_beam_residual':fits['multi_beam']['residual']}).to_csv(OUT/(path.stem+'_fit.csv'),index=False)
    for v in fits.values(): v.pop('prediction'); v.pop('residual'); v.pop('params')
    return {"file":path.name,"material":material,"incidence_deg":angle,"n_assumed":nref,
            "internal_angle_deg":float(np.rad2deg(theta)),"top_interface_reflectance":r1,
            "bottom_interface_reflectance":"not_identifiable_without_epi/substrate optical constants",
            "two_beam":fits['two_beam'],"multi_beam":fits['multi_beam'],"rmse_improvement_fraction":float(improve),
            "multi_beam_significant":significant,"selected_model":chosen,
            "final_thickness_um":fits[chosen]['thickness_um'],"sensitivity_thickness_um":sens,
            "sensitivity_relative_range":float((max(sens)-min(sens))/np.mean(sens)),
            "selected_residual_normality_p":normal_p,"figure":str(fp.relative_to(ROOT)),
            "fit_data":str((OUT/(path.stem+'_fit.csv')).relative_to(ROOT))}

def main():
    results=[]
    for fn,(mat,a,n) in META.items(): results.append(fit_one(DATA/fn,mat,a,n))
    summary=pd.DataFrame([{"attachment":r['file'],"material":r['material'],"angle_deg":r['incidence_deg'],
        "selected_model":r['selected_model'],"multi_beam_significant":r['multi_beam_significant'],
        "thickness_um":r['final_thickness_um'],"two_rmse":r['two_beam']['metrics']['rmse'],
        "multi_rmse":r['multi_beam']['metrics']['rmse'],"rmse_improvement":r['rmse_improvement_fraction'],
        "two_r2":r['two_beam']['metrics']['r2'],"multi_r2":r['multi_beam']['metrics']['r2'] } for r in results])
    summary.to_csv(OUT/'model_comparison.csv',index=False)
    si=[r for r in results if r['material']=='Si']; sic=[r for r in results if r['material']=='SiC']
    cross={m:float(abs(v[0]['final_thickness_um']-v[1]['final_thickness_um'])/np.mean([z['final_thickness_um'] for z in v])) for m,v in [('Si',si),('SiC',sic)]}
    payload={"status":"completed","completed_tasks":["四附件预处理","双光束拟合","Airy型多光束拟合","模型比较与干涉判定","厚度计算","残差评价","±5%初值敏感性分析","角度交叉验证"],
      "key_calculation_results":results,"cross_angle_relative_difference":cross,
      "generated_files":["compute_q3.py","outputs/model_comparison.csv"]+[r['fit_data'] for r in results],
      "generated_figures":[r['figure'] for r in results],"exceptions":["附件未提供外延层与衬底的色散光学常数；采用中红外平均折射率Si=3.42、SiC=2.60，并以相位二次项吸收平滑色散。底界面R2不能独立物理辨识，因此多光束判定同时依据有效q、BIC和RMSE改善。"],
      "decision_rule":"多光束模型RMSE至少改善2%、BIC更低且有效q>=0.03时判为显著。"}
    (ROOT/'result.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__': main()
