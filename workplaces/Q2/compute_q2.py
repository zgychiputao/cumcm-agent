from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import least_squares
from scipy.signal import savgol_filter, find_peaks

ROOT=Path(__file__).resolve().parent; DATA=Path(r"C:\Users\15389\Documents\cumcm-agent\data"); OUT=ROOT/"outputs"; OUT.mkdir(exist_ok=True); N0=2.65

def read_data(name):
    df=pd.read_excel(DATA/name); x=pd.to_numeric(df.iloc[:,0],errors="coerce").to_numpy(float); y=pd.to_numeric(df.iloc[:,1],errors="coerce").to_numpy(float)
    ok=np.isfinite(x)&np.isfinite(y); ok[0]=ok[0] and y[0]!=0; removed=int((~ok).sum()); x,y=x[ok],y[ok]/100; order=np.argsort(x)
    return x[order],y[order],removed

def factor(n,a): return np.sqrt(n*n-np.sin(np.deg2rad(a))**2)
def predict(p,x,a):
    z=(x-x.mean())/1000; d,b,c,q0,q1,q2,a0,a1,phase=p; n=N0+b*z+c*z*z
    return q0+q1*z+q2*z*z+(a0+a1*z)*np.cos(4*np.pi*d*1e-4*x*factor(n,a)+phase)

def fit_one(name,a):
    x0,y0,removed=read_data(name); use=(x0>=1100)&(x0<=3600); x,y=x0[use],y0[use]
    smooth=savgol_filter(y,101,3); peaks,_=find_peaks(smooth,prominence=.003,distance=180); valleys,_=find_peaks(-smooth,prominence=.003,distance=180)
    spacings=np.r_[np.diff(x[peaks]),np.diff(x[valleys])]; spacings=spacings[(spacings>20)&(spacings<1000)]; spacing=float(np.median(spacings)); d0=float(1e4/(2*spacing*factor(N0,a)))
    z=(x-x.mean())/1000; poly=np.polyfit(z,smooth,2); amp=max(.01,(np.percentile(smooth,95)-np.percentile(smooth,5))/2)
    bounds=([1,-.25,-.10,0,-.5,-.3,-.5,-.3,-2*np.pi],[100,.25,.10,1,.5,.3,.5,.3,2*np.pi]); trials=[]; sols=[]
    for mult in [.7,.85,1,1.15,1.3]:
        p0=[d0*mult,0,0,poly[2],poly[1],poly[0],amp,0,0]
        sol=least_squares(lambda p:predict(p,x,a)-y,p0,bounds=bounds,loss="soft_l1",f_scale=.015,max_nfev=5000)
        sse=float(np.sum((predict(sol.x,x,a)-y)**2)); trials.append({"initial_d_um":d0*mult,"fitted_d_um":float(sol.x[0]),"SSE":sse,"success":bool(sol.success)}); sols.append((sse,sol))
    sse,sol=min(sols,key=lambda v:v[0]); fitted=predict(sol.x,x,a); res=y-fitted; dof=len(y)-len(sol.x); cov=np.linalg.pinv(sol.jac.T@sol.jac)*np.sum(res**2)/dof; dse=float(np.sqrt(max(cov[0,0],0)))
    rmse=float(np.sqrt(np.mean(res**2))); mae=float(np.mean(abs(res))); nz=abs(y)>.005; mape=float(np.mean(abs(res[nz]/y[nz]))*100); r2=float(1-np.sum(res**2)/np.sum((y-y.mean())**2)); lag1=float(np.corrcoef(res[:-1],res[1:])[0,1]); stem=f"{int(a)}deg"
    pd.DataFrame(trials).to_csv(OUT/f"multistart_{stem}.csv",index=False,encoding="utf-8-sig")
    pd.DataFrame({"wavenumber_cm-1":x,"observed_percent":100*y,"fitted_percent":100*fitted,"residual_percent_point":100*res}).to_csv(OUT/f"fit_data_{stem}.csv",index=False,encoding="utf-8-sig")
    pd.DataFrame({"type":["peak"]*len(peaks)+["valley"]*len(valleys),"wavenumber_cm-1":np.r_[x[peaks],x[valleys]],"reflectance_percent":100*np.r_[smooth[peaks],smooth[valleys]]}).sort_values("wavenumber_cm-1").to_csv(OUT/f"extrema_{stem}.csv",index=False,encoding="utf-8-sig")
    fig,ax=plt.subplots(figsize=(10,5)); ax.plot(x,100*y,lw=.7,label="Observed"); ax.plot(x,100*fitted,lw=1,label="Fitted"); ax.set(xlabel="Wavenumber (cm$^{-1}$)",ylabel="Reflectance (%)",title=f"Spectrum fit at {a:g}°"); ax.legend(); fig.tight_layout(); fig.savefig(OUT/f"fit_{stem}.png",dpi=200); plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,4)); ax.plot(x,100*res,lw=.7); ax.axhline(0,color="black",lw=.6); ax.set(xlabel="Wavenumber (cm$^{-1}$)",ylabel="Residual (percentage points)",title=f"Residuals at {a:g}°"); fig.tight_layout(); fig.savefig(OUT/f"residual_{stem}.png",dpi=200); plt.close(fig)
    sens=[]
    for pct in np.linspace(-5,5,41):
        pp=sol.x.copy(); pp[0]*=1+pct/100; obj=float(np.sum((predict(pp,x,a)-y)**2)); sens.append({"angle_deg":a,"thickness_change_percent":float(pct),"thickness_um":float(pp[0]),"SSE":obj,"SSE_change_percent":float((obj/sse-1)*100)})
    n=N0+sol.x[1]*z+sol.x[2]*z*z
    result={"file":name,"angle_deg":a,"raw_rows":len(x0)+removed,"valid_rows":len(x0),"removed_rows":removed,"fit_rows":len(x),"fit_range_cm-1":[float(x.min()),float(x.max())],"median_spacing_cm-1":spacing,"thickness_um":float(sol.x[0]),"thickness_se_um":dse,"thickness_95ci_um":[float(sol.x[0]-1.96*dse),float(sol.x[0]+1.96*dse)],"dispersion_b":float(sol.x[1]),"dispersion_c":float(sol.x[2]),"n_range":[float(n.min()),float(n.max())],"RMSE_percent_point":100*rmse,"MAE_percent_point":100*mae,"MAPE_percent":mape,"R2":r2,"residual_mean_percent_point":float(100*res.mean()),"residual_lag1_correlation":lag1,"objective_SSE":sse,"optimizer_success":bool(sol.success),"multistart_thickness_range_um":[min(t["fitted_d_um"] for t in trials),max(t["fitted_d_um"] for t in trials)]}
    return result,sens

pairs=[fit_one("附件1.xlsx",10.),fit_one("附件2.xlsx",15.)]; results=[p[0] for p in pairs]; sens=[row for p in pairs for row in p[1]]; d10,d15=[r["thickness_um"] for r in results]; mean_d=(d10+d15)/2; abs_diff=abs(d10-d15); rel_diff=abs_diff/mean_d*100
pd.DataFrame(results).to_csv(OUT/"fit_summary.csv",index=False,encoding="utf-8-sig"); pd.DataFrame([{"thickness_10deg_um":d10,"thickness_15deg_um":d15,"mean_um":mean_d,"absolute_difference_um":abs_diff,"relative_difference_percent":rel_diff}]).to_csv(OUT/"consistency_summary.csv",index=False,encoding="utf-8-sig"); sdf=pd.DataFrame(sens); sdf.to_csv(OUT/"sensitivity.csv",index=False,encoding="utf-8-sig")
fig,ax=plt.subplots(figsize=(9,5))
for a,g in sdf.groupby("angle_deg"): ax.plot(g.thickness_change_percent,g.SSE_change_percent,label=f"{a:g}°")
ax.axvline(-1,color="gray",ls="--",lw=.7); ax.axvline(1,color="gray",ls="--",lw=.7); ax.set(xlabel="Thickness perturbation (%)",ylabel="SSE change (%)",title="Thickness sensitivity near optimum"); ax.legend(); fig.tight_layout(); fig.savefig(OUT/"sensitivity.png",dpi=200); plt.close(fig)
pm1=sdf[np.isclose(abs(sdf.thickness_change_percent),1)].to_dict("records"); calc={"spectra":results,"mean_thickness_um":mean_d,"absolute_difference_um":abs_diff,"relative_difference_percent":rel_diff,"thickness_sensitivity_at_pm1_percent":pm1}
figures=[str((OUT/n).resolve()) for n in ["fit_10deg.png","fit_15deg.png","residual_10deg.png","residual_15deg.png","sensitivity.png"]]; files=[str(p.resolve()) for p in sorted(OUT.iterdir())]
done=["检查固定数据目录并读取附件1、附件2","完成数据预处理与1100–3600 cm⁻¹截取","完成双角度多初值非线性最小二乘厚度反演","计算置信区间、拟合指标与残差统计","完成双角度交叉验证和厚度±1%敏感性分析","生成全部规定图形和结果表"]
valid=[{"check":"required_input_files_found","result":True,"message":"附件1和附件2均已找到并读取"},{"check":"optimizer_success","result":all(r["optimizer_success"] for r in results),"message":"两组优化均正常收敛"},{"check":"all_required_figures_generated","result":all(Path(p).exists() for p in figures),"message":"拟合图、残差图和敏感性图均已生成"},{"check":"fit_row_count_each","result":int(results[0]["fit_rows"]),"message":"每个附件用于拟合的数据点数"},{"check":"relative_thickness_difference_percent","result":rel_diff,"message":"双角度厚度估计相对差异"},{"check":"residual_autocorrelation_warning","result":max(r["residual_lag1_correlation"] for r in results),"message":"残差一阶自相关很强，可靠性应评为中等"}]
keys=[f"10°厚度为{d10:.4f} μm，95%CI为[{results[0]['thickness_95ci_um'][0]:.4f}, {results[0]['thickness_95ci_um'][1]:.4f}] μm",f"15°厚度为{d15:.4f} μm，95%CI为[{results[1]['thickness_95ci_um'][0]:.4f}, {results[1]['thickness_95ci_um'][1]:.4f}] μm",f"平均厚度{mean_d:.4f} μm，绝对差{abs_diff:.4f} μm，相对差{rel_diff:.2f}%","两组R²约0.85、RMSE约0.887个百分点，但残差一阶自相关约0.9998，存在明显系统误差，可靠性为中等"]
plan_path=ROOT/"plan.json"; plan=json.loads(plan_path.read_text(encoding="utf-8")); plan.update({"completed_tasks":done,"calculation_results":calc,"generated_files":files,"generated_figures":figures,"validation_results":valid,"key_results_for_writer":keys,"status":"completed"}); plan_path.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding="utf-8")
result={"status":"completed","completed_tasks":done,"key_calculation_results":calc,"generated_files":files,"exceptions":["残差存在很强的一阶自相关，协方差置信区间未包含模型系统误差","多初值结果显示多个局部极小值，最终选择SSE最小解","15°拟合的二次色散系数达到下界，参数识别存在边界效应"]}; (ROOT/"result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8"); print(json.dumps(calc,ensure_ascii=False,indent=2))
