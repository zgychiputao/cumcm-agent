from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter, find_peaks
from scipy.optimize import minimize_scalar

WORK = Path(__file__).resolve().parent
DATA = Path(r"C:\Users\15389\Documents\cumcm-agent\data")
OUT = WORK / "outputs"
OUT.mkdir(exist_ok=True)

N_REF = 2.60                 # 附件未提供色散数据，采用测量波段内常数近似
ANGLES = [10.0, 15.0]
FIT_RANGE = (1500.0, 3500.0)


def hampel(y, half_window=7, nsigma=5.0):
    s = pd.Series(y)
    med = s.rolling(2 * half_window + 1, center=True, min_periods=1).median()
    dev = (s - med).abs()
    mad = dev.rolling(2 * half_window + 1, center=True, min_periods=1).median()
    threshold = nsigma * 1.4826 * mad
    bad = (dev > threshold) & (mad > 0)
    clean = s.copy()
    clean[bad] = med[bad]
    return clean.to_numpy(), bad.to_numpy()


def design_matrix(x, phase):
    z = (x - x.mean()) / (np.ptp(x) / 2)
    # 三次缓变基线；一阶包络调制的正余弦干涉项
    return np.column_stack([
        np.ones_like(z), z, z**2, z**3,
        np.cos(phase), np.sin(phase), z*np.cos(phase), z*np.sin(phase)
    ])


def fit_at_d(x, y, d_um, n_ref, angle_deg):
    optical = np.sqrt(n_ref**2 - np.sin(np.deg2rad(angle_deg))**2)
    phase = 4 * np.pi * d_um * 1e-4 * optical * x
    X = design_matrix(x, phase)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    pred = X @ beta
    return np.sum((y-pred)**2), pred, beta


def optimize_thickness(x, y, n_ref, angle_deg):
    grid = np.linspace(1.0, 30.0, 2901)
    sses = np.array([fit_at_d(x, y, d, n_ref, angle_deg)[0] for d in grid])
    d0 = grid[np.argmin(sses)]
    lo, hi = max(1.0, d0-0.08), min(30.0, d0+0.08)
    opt = minimize_scalar(lambda d: fit_at_d(x, y, d, n_ref, angle_deg)[0],
                          bounds=(lo, hi), method='bounded', options={'xatol': 1e-10})
    sse, pred, beta = fit_at_d(x, y, opt.x, n_ref, angle_deg)
    return opt.x, pred, beta, sse


def scan_sse(x, y, n_ref, angle_deg):
    grid = np.linspace(1.0, 30.0, 2901)
    sses = np.array([fit_at_d(x, y, d, n_ref, angle_deg)[0] for d in grid])
    local = np.where((sses[1:-1] < sses[:-2]) & (sses[1:-1] < sses[2:]))[0] + 1
    ranked = local[np.argsort(sses[local])]
    ratio = float(sses[ranked[1]] / sses[ranked[0]]) if len(ranked) > 1 else None
    return grid, sses, ratio


def metrics(y, pred):
    r = y-pred
    sse = float(r @ r)
    sst = float(((y-y.mean())**2).sum())
    return dict(rmse=float(np.sqrt(np.mean(r*r))), mae=float(np.mean(abs(r))),
                r2=float(1-sse/sst), residual_mean=float(r.mean()),
                residual_lag1=float(np.corrcoef(r[:-1], r[1:])[0, 1]))


def block_bootstrap(x, y, pred, n_ref, angle, seed=2026, reps=120, block=80):
    rng = np.random.default_rng(seed)
    resid = y-pred
    vals=[]
    center=optimize_thickness(x, pred, n_ref, angle)[0]
    for _ in range(reps):
        starts=rng.integers(0, len(y)-block+1, size=int(np.ceil(len(y)/block)))
        rb=np.concatenate([resid[s:s+block] for s in starts])[:len(y)]
        opt=minimize_scalar(lambda d: fit_at_d(x, pred+rb, d, n_ref, angle)[0],
                            bounds=(center-0.5,center+0.5),method='bounded')
        vals.append(opt.x)
    return np.percentile(vals, [2.5, 50, 97.5]).tolist(), float(np.std(vals, ddof=1))


files = [DATA / '附件1.xlsx', DATA / '附件2.xlsx']
if not all(file.is_file() for file in files):
    raise FileNotFoundError('附件1或附件2缺失')

summaries=[]; extrema_rows=[]; sensitivity_rows=[]; records=[]; scan_rows=[]
for file, angle in zip(files, ANGLES):
    raw=pd.read_excel(file).iloc[:,:2].apply(pd.to_numeric, errors='coerce').dropna()
    x_all=raw.iloc[:,0].to_numpy(); y_all=raw.iloc[:,1].to_numpy()
    y_clean, bad=hampel(y_all)
    mask=(x_all>=FIT_RANGE[0]) & (x_all<=FIT_RANGE[1])
    x=x_all[mask]; y=y_clean[mask]
    smooth=savgol_filter(y, 101, 3)
    peaks, pp=find_peaks(smooth, prominence=0.10, distance=250)
    valleys, vp=find_peaks(-smooth, prominence=0.10, distance=250)
    optical=np.sqrt(N_REF**2-np.sin(np.deg2rad(angle))**2)
    spacings=np.diff(x[peaks])
    d_peak=1/(2*optical*np.median(spacings))*1e4
    for kind, ids, props in [('peak',peaks,pp),('valley',valleys,vp)]:
        positions = x[ids]
        for sequence, (idx,prom) in enumerate(zip(ids,props['prominences'])):
            extrema_rows.append({'file':file.name,'angle_deg':angle,'type':kind,
                                 'wavenumber_cm-1':x[idx],'reflectance_pct':smooth[idx],
                                 'spacing_from_previous_cm-1':
                                     (float(positions[sequence]-positions[sequence-1]) if sequence else np.nan),
                                 'prominence':prom})
    d,pred,beta,sse=optimize_thickness(x,y,N_REF,angle)
    met=metrics(y,pred)
    ci,std=block_bootstrap(x,y,pred,N_REF,angle)
    grid, grid_sse, second_best_ratio = scan_sse(x,y,N_REF,angle)
    scan_rows.extend({'file':file.name,'angle_deg':angle,'thickness_um':float(gd),'SSE':float(gs)}
                     for gd,gs in zip(grid,grid_sse))
    midpoint=(x.min()+x.max())/2
    left=x<=midpoint; right=x>midpoint
    d_left=optimize_thickness(x[left],y[left],N_REF,angle)[0]
    d_right=optimize_thickness(x[right],y[right],N_REF,angle)[0]
    row={'file':file.name,'angle_deg':angle,'n_assumed':N_REF,
         'fit_min_cm-1':FIT_RANGE[0],'fit_max_cm-1':FIT_RANGE[1],
         'n_points':len(x),'outliers_replaced_full_spectrum':int(bad.sum()),
         'n_peaks':len(peaks),'n_valleys':len(valleys),
         'median_peak_spacing_cm-1':float(np.median(spacings)),
         'peak_initial_thickness_um':float(d_peak),'fitted_thickness_um':float(d),
         'left_half_thickness_um':float(d_left),'right_half_thickness_um':float(d_right),
         'half_range_difference_um':float(abs(d_left-d_right)),
         'second_to_best_local_minimum_sse_ratio':second_best_ratio,
         'bootstrap_std_um':std,'ci95_low_um':ci[0],'ci95_high_um':ci[2],**met}
    summaries.append(row)
    records.append((file.name,angle,x,y,smooth,pred,y-pred,d))
    for factor in [0.99,1.0,1.01]:
        dn=N_REF*factor
        ds=optimize_thickness(x,y,dn,angle)[0]
        sensitivity_rows.append({'file':file.name,'angle_deg':angle,'test':'refractive_index',
                                 'setting':f'{factor:.2f} n','n_value':dn,'thickness_um':ds,
                                 'change_pct':100*(ds/d-1)})
    for prom in [0.08,0.10,0.15,0.20,0.30]:
        ids,_=find_peaks(smooth,prominence=prom,distance=250)
        if len(ids)>=3:
            ds=1/(2*optical*np.median(np.diff(x[ids])))*1e4
            sensitivity_rows.append({'file':file.name,'angle_deg':angle,'test':'peak_threshold',
                                     'setting':f'prominence={prom:.2f}','n_value':np.nan,
                                     'thickness_um':ds,'change_pct':100*(ds/d-1)})
    for delta in [-0.01,0.01]:
        perturbed_sse=fit_at_d(x,y,d+delta,N_REF,angle)[0]
        sensitivity_rows.append({'file':file.name,'angle_deg':angle,'test':'thickness_delta',
                                 'setting':f'{delta:+.2f} um','n_value':np.nan,
                                 'thickness_um':d+delta,'change_pct':100*(perturbed_sse/sse-1)})

summary=pd.DataFrame(summaries)
extrema=pd.DataFrame(extrema_rows)
sensitivity=pd.DataFrame(sensitivity_rows)
scan_df=pd.DataFrame(scan_rows)
summary.to_csv(OUT/'fit_summary.csv',index=False,encoding='utf-8-sig')
extrema.to_csv(OUT/'extrema.csv',index=False,encoding='utf-8-sig')
sensitivity.to_csv(OUT/'sensitivity.csv',index=False,encoding='utf-8-sig')
scan_df.to_csv(OUT/'sse_scan.csv',index=False,encoding='utf-8-sig')

# 按 plan.json 的 4 张表拆分为可直接引用的 CSV。
preprocessing_cols = ['file','angle_deg','outliers_replaced_full_spectrum','fit_min_cm-1',
                      'fit_max_cm-1','n_points','n_peaks','n_valleys',
                      'median_peak_spacing_cm-1','peak_initial_thickness_um']
fit_cols = ['file','angle_deg','fitted_thickness_um','rmse','mae','r2',
            'residual_mean','residual_lag1']
reliability_cols = ['file','angle_deg','left_half_thickness_um','right_half_thickness_um',
                    'half_range_difference_um','second_to_best_local_minimum_sse_ratio',
                    'bootstrap_std_um','ci95_low_um','ci95_high_um']
summary[preprocessing_cols].to_csv(OUT/'table1_preprocessing.csv',index=False,encoding='utf-8-sig')
summary[fit_cols].to_csv(OUT/'table2_fit_metrics.csv',index=False,encoding='utf-8-sig')
summary[reliability_cols].to_csv(OUT/'table3_reliability.csv',index=False,encoding='utf-8-sig')

fig,ax=plt.subplots(figsize=(9,5))
for (name, angle),g in scan_df.groupby(['file','angle_deg']):
    ax.semilogy(g.thickness_um,g.SSE,label=f'{angle:g} deg')
ax.set_xlabel('Thickness (um)'); ax.set_ylabel('SSE (log scale)'); ax.set_title('Global thickness scan')
ax.grid(alpha=.25); ax.legend(); fig.tight_layout(); fig.savefig(OUT/'sse_scan.png',dpi=180); plt.close(fig)

fig,axs=plt.subplots(2,1,figsize=(11,8),sharex=True)
for ax,(name,angle,x,y,smooth,pred,resid,d) in zip(axs,records):
    ax.plot(x,y,color='0.75',lw=.7,label='cleaned observations')
    ax.plot(x,pred,'r',lw=1.2,label='nonlinear interference fit')
    ax.set_ylabel('Reflectance (%)'); ax.set_title(f'{angle:.0f} deg: d={d:.4f} um')
    ax.legend()
axs[-1].set_xlabel('Wavenumber (cm$^{-1}$)'); fig.tight_layout(); fig.savefig(OUT/'spectral_fits.png',dpi=180); plt.close(fig)

fig,axs=plt.subplots(2,1,figsize=(11,6),sharex=True)
for ax,(name,angle,x,y,smooth,pred,resid,d) in zip(axs,records):
    ax.plot(x,resid,lw=.65); ax.axhline(0,color='k',lw=.6)
    ax.set_ylabel('Residual (%)'); ax.set_title(f'{angle:.0f} deg, lag-1 r={np.corrcoef(resid[:-1],resid[1:])[0,1]:.3f}')
axs[-1].set_xlabel('Wavenumber (cm$^{-1}$)'); fig.tight_layout(); fig.savefig(OUT/'residuals.png',dpi=180); plt.close(fig)

fig,ax=plt.subplots(figsize=(9,5))
for (name, angle),g in sensitivity[sensitivity.test=='refractive_index'].groupby(['file','angle_deg']):
    ax.plot(g.n_value,g.thickness_um,'o-',label=f'{angle:g} deg')
ax.set_xlabel('Assumed refractive index'); ax.set_ylabel('Fitted thickness (um)'); ax.grid(alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(OUT/'refractive_index_sensitivity.png',dpi=180); plt.close(fig)

d1,d2=summary.fitted_thickness_um
relative_difference=abs(d1-d2)/((d1+d2)/2)*100
weights=1/summary.bootstrap_std_um.to_numpy()**2
combined=float(np.average(summary.fitted_thickness_um,weights=weights))
combined_se=float(np.sqrt(1/weights.sum()))
n_sens=sensitivity[sensitivity.test=='refractive_index'].groupby('file').change_pct.agg(['min','max'])
peak_sens=sensitivity[sensitivity.test=='peak_threshold'].groupby('file').thickness_um.agg(['min','max'])
combined_table = pd.DataFrame([{
    'thickness_10deg_um':float(d1), 'thickness_15deg_um':float(d2),
    'relative_difference_pct':float(relative_difference),
    'variance_weighted_thickness_um':combined,
    'combined_standard_error_um':combined_se,
    'combined_ci95_low_um':combined-1.96*combined_se,
    'combined_ci95_high_um':combined+1.96*combined_se
}])
combined_table.to_csv(OUT/'table4_combined_thickness.csv',index=False,encoding='utf-8-sig')

result={
  'status':'completed',
  'completed_tasks':[
    '读取附件1和附件2并提取波数、反射率','Hampel异常点处理与Savitzky-Golay平滑极值检测',
    '由相邻峰间距计算厚度初值','附件无折射率数据时采用n=2.60常数近似',
    '建立缓变基线与干涉项的非线性最小二乘模型','分别拟合10°与15°数据',
    '计算RMSE、MAE、R²及残差诊断','生成1–30 μm全局SSE扫描曲线并检查局部唯一性',
    '完成左右半区交叉验证、厚度±0.01 μm及折射率±1%敏感性分析','比较双角度厚度一致性'
  ],
  'key_results':{
    'fits':summaries,
    'combined_thickness_um':combined,
    'combined_standard_error_um':combined_se,
    'combined_approx_ci95_um':[combined-1.96*combined_se,combined+1.96*combined_se],
    'two_angle_relative_difference_pct':float(relative_difference),
    'refractive_index_sensitivity_change_pct':n_sens.to_dict('index'),
    'peak_threshold_thickness_range_um':peak_sens.to_dict('index'),
    'model_note':'附件未含独立折射率数据，按task.json许可采用n=2.60常数近似；绝对厚度受该假设支配。'
  },
  'generated_files':[str(OUT/'fit_summary.csv'),str(OUT/'extrema.csv'),str(OUT/'sensitivity.csv'),
                     str(OUT/'sse_scan.csv'),str(OUT/'spectral_fits.png'),str(OUT/'residuals.png'),
                     str(OUT/'refractive_index_sensitivity.png'),str(OUT/'sse_scan.png'),
                     str(OUT/'table1_preprocessing.csv'),str(OUT/'table2_fit_metrics.csv'),
                     str(OUT/'table3_reliability.csv'),str(OUT/'table4_combined_thickness.csv'),
                     str(WORK/'analysis_q2.py'),str(WORK/'result.json')],
  'exceptions':[
    '残差均值近零且拟合优度高，但一阶自相关系数约0.99，残差并非随机分布，说明常数折射率与简化包络仍留下系统结构；自举区间主要反映统计波动，未完全覆盖折射率模型误差。'
  ]
}
(WORK/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

# 仅回写 plan.json 允许修改的字段，保护既定模型与解题步骤。
plan_path = WORK / 'plan.json'
plan = json.loads(plan_path.read_text(encoding='utf-8'))
plan['completed_tasks'] = result['completed_tasks']
plan['calculation_results'] = result['key_results']
plan['generated_files'] = result['generated_files']
plan['generated_figures'] = [
    str(OUT/'spectral_fits.png'), str(OUT/'residuals.png'),
    str(OUT/'sse_scan.png'), str(OUT/'refractive_index_sensitivity.png')
]
plan['validation_results'] = [
    {'check':'required_input_files_found','result':all(file.is_file() for file in files),
     'message':'固定数据目录中的附件1和附件2均已找到并读取'},
    {'check':'all_fits_have_r2_above_0.98','result':bool((summary.r2 > 0.98).all()),
     'message':'两角度拟合的R²均大于0.98'},
    {'check':'two_angle_relative_difference_below_1pct','result':bool(relative_difference < 1),
     'message':'双角度厚度相对差异小于1%'},
    {'check':'two_angle_relative_difference_pct','result':float(relative_difference),
     'message':'双角度厚度估计的相对差异百分比'},
    {'check':'combined_thickness_um','result':combined,
     'message':'方差加权合并厚度'},
    {'check':'all_required_outputs_exist','result':all(Path(p).exists() for p in result['generated_files']),
     'message':'计划要求的数据表、图形和JSON文件均已生成'},
    {'check':'residual_autocorrelation_warning','result':float(summary.residual_lag1.max()),
     'message':'残差一阶自相关较强，表明简化模型仍留有系统结构'}
]
plan['key_results_for_writer'] = [
    f"10°厚度{d1:.4f} μm，15°厚度{d2:.4f} μm，相对差异{relative_difference:.3f}%。",
    f"方差加权合并厚度为{combined:.4f} μm，合并标准误为{combined_se:.4f} μm，近似95%CI为[{combined-1.96*combined_se:.4f}, {combined+1.96*combined_se:.4f}] μm。",
    f"拟合优度：10° R²={summary.iloc[0].r2:.4f}、RMSE={summary.iloc[0].rmse:.4f}百分点；15° R²={summary.iloc[1].r2:.4f}、RMSE={summary.iloc[1].rmse:.4f}百分点。",
    '折射率±1%导致厚度约−1.00%至+1.02%的变化，绝对厚度对n=2.60常数假设敏感。',
    f"局部次优/全局最优SSE比分别为{summary.iloc[0].second_to_best_local_minimum_sse_ratio:.2f}和{summary.iloc[1].second_to_best_local_minimum_sse_ratio:.2f}，但残差lag-1自相关约0.99，应保留系统误差警示。"
]
plan['status'] = 'completed'
plan_path.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result['key_results'],ensure_ascii=False,indent=2))
