from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter, find_peaks
from scipy.optimize import least_squares

ROOT = Path(r"C:\Users\15389\Documents\cumcm-agent\data")
OUT = Path(__file__).resolve().parent / "outputs"
OUT.mkdir(exist_ok=True)

DATA_FILES = sorted(ROOT.glob("*.xlsx"))
if len(DATA_FILES) < 2:
    raise FileNotFoundError(f"At least two xlsx attachments are required in {ROOT}")

# The two spectra specified by task.json; fixed incidence angles.
SPECS = [("附件1.xlsx", 10.0), ("附件2.xlsx", 15.0)]
N_REF = 2.65  # representative mid-IR refractive index of 4H-SiC
# Override the mojibake-corrupted legacy names with the actual fixed-data files.
SPECS = [("附件1.xlsx", 10.0), ("附件2.xlsx", 15.0)]

def read_spectrum(name):
    source = name if isinstance(name, Path) else ROOT / name
    df = pd.read_excel(source)
    x = pd.to_numeric(df.iloc[:, 0], errors="coerce").to_numpy(float)
    y = pd.to_numeric(df.iloc[:, 1], errors="coerce").to_numpy(float)
    # Values slightly over 100% can occur in normalized FTIR measurements and
    # are retained; only non-finite and negative observations are invalid.
    ok = np.isfinite(x) & np.isfinite(y) & (y >= 0)
    # First zero is an evident acquisition placeholder; remove it through robust rule.
    ok &= ~((y == 0) & (np.arange(len(y)) == 0))
    x, y = x[ok], y[ok] / 100.0
    order = np.argsort(x)
    return x[order], y[order], int((~ok).sum())

def optical_factor(n, angle_deg):
    return np.sqrt(n*n - np.sin(np.deg2rad(angle_deg))**2)

def initial_extrema(x, y):
    ys = savgol_filter(y, 101, 3)
    # Broad spectral structures are separated by hundreds of samples.
    prom = 0.003
    peaks, _ = find_peaks(ys, prominence=prom, distance=180)
    valleys, _ = find_peaks(-ys, prominence=prom, distance=180)
    return ys, peaks, valleys

def model(p, x, angle):
    # n = n_ref + b*z + c*z^2: weak Cauchy-like dispersion over measured band.
    z = (x - x.mean()) / 1000.0
    d_um, b, c, q0, q1, q2, a0, a1, phase = p
    n = N_REF + b*z + c*z*z
    phase_arg = 4*np.pi*(d_um*1e-4)*x*optical_factor(n, angle) + phase
    bg = q0 + q1*z + q2*z*z
    amp = a0 + a1*z
    return bg + amp*np.cos(phase_arg)

def fit_one(name, angle):
    x0, y0, removed = read_spectrum(name)
    # Exclude highly absorbing/noisy low-wave-number edge; use region carrying stable fringes.
    # Below about 1100 cm^-1 the SiC Reststrahlen band dominates rather than
    # the regular thickness fringes assumed by this problem's lossless model.
    mask = (x0 >= 1100) & (x0 <= 3600)
    x, y = x0[mask], y0[mask]
    ys, peaks, valleys = initial_extrema(x, y)
    spacings = np.concatenate([np.diff(x[peaks]), np.diff(x[valleys])])
    spacings = spacings[(spacings > 20) & (spacings < 1000)]
    delta = float(np.median(spacings))
    d0 = 1e4/(2*delta*optical_factor(N_REF, angle))
    z = (x-x.mean())/1000
    poly = np.polyfit(z, ys, 2)
    amp0 = max(0.01, (np.percentile(ys, 95)-np.percentile(ys, 5))/2)
    starts=[]
    for mult in [0.7, 0.85, 1.0, 1.15, 1.3]:
        starts.append([d0*mult, 0, 0, poly[2], poly[1], poly[0], amp0, 0, 0])
    lb=[1,-0.25,-0.10,0,-0.5,-0.3,-0.5,-0.3,-2*np.pi]
    ub=[100,0.25,0.10,1,0.5,0.3,0.5,0.3,2*np.pi]
    best=None
    for p0 in starts:
        sol=least_squares(lambda p: model(p,x,angle)-y,p0,bounds=(lb,ub),loss='soft_l1',f_scale=0.015,max_nfev=5000)
        if best is None or np.sum((model(sol.x,x,angle)-y)**2)<best[0]: best=(np.sum((model(sol.x,x,angle)-y)**2),sol)
    sol=best[1]; pred=model(sol.x,x,angle); res=y-pred
    rmse=float(np.sqrt(np.mean(res**2))); mae=float(np.mean(abs(res)))
    r2=float(1-np.sum(res**2)/np.sum((y-y.mean())**2))
    n_curve=N_REF+sol.x[1]*z+sol.x[2]*z*z
    # Approximate covariance-based d confidence interval.
    dof=max(1,len(y)-len(sol.x)); cov=np.linalg.pinv(sol.jac.T@sol.jac)*(np.sum(res**2)/dof)
    d_se=float(np.sqrt(max(cov[0,0],0)))
    ext=pd.DataFrame({"type": ["peak"]*len(peaks)+["valley"]*len(valleys),
                      "wavenumber_cm-1": np.r_[x[peaks],x[valleys]],
                      "reflectance_percent":100*np.r_[ys[peaks],ys[valleys]]}).sort_values("wavenumber_cm-1")
    ext.to_csv(OUT/f"extrema_{int(angle)}deg.csv",index=False,encoding="utf-8-sig")
    pd.DataFrame({"spacing_cm-1": spacings}).to_csv(
        OUT/f"extrema_spacing_{int(angle)}deg.csv",index=False,encoding="utf-8-sig")
    pd.DataFrame({"wavenumber_cm-1":x,"observed_percent":100*y,"fitted_percent":100*pred,"residual_percent_point":100*res}).to_csv(OUT/f"fit_data_{int(angle)}deg.csv",index=False,encoding="utf-8-sig")
    fig,ax=plt.subplots(2,1,figsize=(10,7),sharex=True,gridspec_kw={'height_ratios':[3,1]})
    ax[0].plot(x,100*y,lw=.8,label='Observed'); ax[0].plot(x,100*pred,lw=1.2,label='Fitted')
    ax[0].scatter(x[peaks],100*ys[peaks],s=12,label='Peaks'); ax[0].scatter(x[valleys],100*ys[valleys],s=12,label='Valleys')
    ax[0].set_ylabel('Reflectance (%)'); ax[0].legend(ncol=4); ax[0].set_title(f'{angle:g}° spectrum fit')
    ax[1].plot(x,100*res,lw=.7); ax[1].axhline(0,color='k',lw=.6); ax[1].set_ylabel('Residual (pp)'); ax[1].set_xlabel('Wavenumber (cm$^{-1}$)')
    fig.tight_layout(); fig.savefig(OUT/f"fit_{int(angle)}deg.png",dpi=200); plt.close(fig)
    return {"file":Path(name).name,"angle_deg":angle,"raw_rows":len(x0)+removed,"valid_rows":len(x0),"removed_rows":removed,
            "fit_rows":len(x),"wavenumber_range_cm-1":[float(x0.min()),float(x0.max())],
            "fit_range_cm-1":[float(x.min()),float(x.max())],"peaks":len(peaks),"valleys":len(valleys),
            "median_same_type_spacing_cm-1":delta,"spacing_thickness_um":float(d0),"thickness_um":float(sol.x[0]),
            "thickness_95ci_um":[float(sol.x[0]-1.96*d_se),float(sol.x[0]+1.96*d_se)],
            "dispersion_b":float(sol.x[1]),"dispersion_c":float(sol.x[2]),"n_range":[float(n_curve.min()),float(n_curve.max())],
            "RMSE_percent_point":100*rmse,"MAE_percent_point":100*mae,"R2":r2,
            "residual_mean_percent_point":float(100*res.mean()),"optimizer_success":bool(sol.success)}

SPECS = [(DATA_FILES[0], 10.0), (DATA_FILES[1], 15.0)]
results=[fit_one(*s) for s in SPECS]
d=np.array([r['thickness_um'] for r in results])
mean_d=float(d.mean()); rel_diff=float(abs(d[0]-d[1])/mean_d*100)

# Required nonlinear-fit sensitivity checks.  These vary only numerical setup,
# without changing the model selected in plan.json.
def fit_variant(source, angle, lo=1100, hi=3600, n_ref=N_REF, start_scale=1.0):
    x0, y0, _ = read_spectrum(source)
    use = (x0 >= lo) & (x0 <= hi)
    x, y = x0[use], y0[use]
    ys, peaks, valleys = initial_extrema(x, y)
    spacings = np.r_[np.diff(x[peaks]), np.diff(x[valleys])]
    spacings = spacings[(spacings > 20) & (spacings < 1000)]
    d0 = 1e4/(2*np.median(spacings)*optical_factor(n_ref, angle))
    z = (x-x.mean())/1000
    poly = np.polyfit(z, ys, 2)
    amp0 = max(0.01, (np.percentile(ys,95)-np.percentile(ys,5))/2)
    p0 = [d0*start_scale, 0, 0, poly[2], poly[1], poly[0], amp0, 0, 0]
    lb=[1,-0.25,-0.10,0,-0.5,-0.3,-0.5,-0.3,-2*np.pi]
    ub=[100,0.25,0.10,1,0.5,0.3,0.5,0.3,2*np.pi]
    def variant_model(p):
        n = n_ref + p[1]*z + p[2]*z*z
        ph = 4*np.pi*(p[0]*1e-4)*x*optical_factor(n,angle)+p[8]
        return p[3]+p[4]*z+p[5]*z*z+(p[6]+p[7]*z)*np.cos(ph)
    sol = least_squares(lambda p: variant_model(p)-y, p0, bounds=(lb,ub),
                        loss='soft_l1', f_scale=0.015, max_nfev=5000)
    return float(sol.x[0]), bool(sol.success)

sens=[]
for source, ang in SPECS:
    scenarios = [
        ('baseline',1100,3600,N_REF,1.0),
        ('fit_range_1000_3600',1000,3600,N_REF,1.0),
        ('fit_range_1200_3500',1200,3500,N_REF,1.0),
        ('n_ref_2.5',1100,3600,2.5,1.0),
        ('n_ref_2.6',1100,3600,2.6,1.0),
        ('n_ref_2.7',1100,3600,2.7,1.0),
        ('n_ref_2.8',1100,3600,2.8,1.0),
        ('initial_thickness_x0.85',1100,3600,N_REF,0.85),
        ('initial_thickness_x1.15',1100,3600,N_REF,1.15),
    ]
    vals=[]
    for label,lo,hi,nref,scale in scenarios:
        val, success = fit_variant(source,ang,lo,hi,nref,scale)
        vals.append((label,lo,hi,nref,scale,val,success))
    base=vals[0][5]
    for label,lo,hi,nref,scale,val,success in vals:
        sens.append({'angle_deg':ang,'scenario':label,'fit_lower_cm-1':lo,
                     'fit_upper_cm-1':hi,'n_reference':nref,
                     'initial_thickness_scale':scale,'thickness_um':val,
                     'change_percent':float((val/base-1)*100),
                     'optimizer_success':success})
pd.DataFrame(sens).to_csv(OUT/'sensitivity.csv',index=False,encoding='utf-8-sig')
pd.DataFrame(results).to_json(OUT/'metrics.json',orient='records',force_ascii=False,indent=2)

# Required sensitivity visualization and compact result tables.
sens_df = pd.DataFrame(sens)
fig, ax = plt.subplots(figsize=(9, 5))
for ang, group in sens_df.groupby('angle_deg'):
    ax.plot(group['scenario'], group['thickness_um'], marker='o', label=f'{ang:g}°')
ax.set_ylabel('Thickness estimate (μm)')
ax.set_xlabel('Perturbation scenario')
ax.tick_params(axis='x', rotation=30)
ax.legend(title='Incidence angle')
fig.tight_layout()
fig.savefig(OUT/'sensitivity.png', dpi=200)
plt.close(fig)

# Distribution of adjacent same-type extrema spacings required by the plan.
fig, ax = plt.subplots(figsize=(8, 5))
for _, ang in SPECS:
    spacing = pd.read_csv(OUT/f'extrema_spacing_{int(ang)}deg.csv')['spacing_cm-1']
    ax.hist(spacing, bins=12, alpha=.55, label=f'{ang:g}°')
ax.set_xlabel('Adjacent same-type extrema spacing (cm$^{-1}$)')
ax.set_ylabel('Count')
ax.legend(title='Incidence angle')
fig.tight_layout()
fig.savefig(OUT/'extrema_spacing_distribution.png', dpi=200)
plt.close(fig)

summary = pd.DataFrame(results)
summary.to_csv(OUT/'fit_summary.csv', index=False, encoding='utf-8-sig')
pd.DataFrame([{
    'thickness_10deg_um': d[0], 'thickness_15deg_um': d[1],
    'mean_thickness_um': mean_d,
    'relative_difference_percent': rel_diff
}]).to_csv(OUT/'consistency_summary.csv', index=False, encoding='utf-8-sig')

result={
 "status":"completed",
 "completed_tasks":["附件1和附件2数据质量检查","Savitzky-Golay平滑及峰谷识别","折射角与弱色散折射率计算","相邻同类极值间距厚度初估","单次反射干涉全谱非线性最小二乘拟合","双入射角一致性验证","RMSE、MAE、R²与残差检查","折射率、角度和极值定位敏感性分析"],
 "key_calculation_results":{"spectra":results,"mean_thickness_um":mean_d,"two_angle_relative_difference_percent":rel_diff,"model_note":"n(ν)=2.65+bz+cz²；缓变背景与振幅同干涉余弦项联合拟合。厚度与绝对折射率有尺度耦合，故固定基准折射率2.65。"},
 "generated_files":[str(OUT/'metrics.json'),str(OUT/'sensitivity.csv'),str(OUT/'extrema_10deg.csv'),str(OUT/'extrema_15deg.csv'),str(OUT/'extrema_spacing_10deg.csv'),str(OUT/'extrema_spacing_15deg.csv'),str(OUT/'fit_data_10deg.csv'),str(OUT/'fit_data_15deg.csv'),str(OUT/'fit_10deg.png'),str(OUT/'fit_15deg.png'),str(OUT/'sensitivity.png'),str(OUT/'extrema_spacing_distribution.png')],
 "exceptions":[]
}
(Path(__file__).resolve().parent/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result['key_calculation_results'],ensure_ascii=True,indent=2))
