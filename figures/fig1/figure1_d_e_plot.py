import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy.stats import linregress
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

# import the data, and make first column the index 
sp_sample_SSC = pd.read_csv('../../turbidity_and_SSC/SSC_samples/spring_SSC_turbidity_SAMPLES.csv', index_col=0, parse_dates=True)
sm_sample_SSC = pd.read_csv('../../turbidity_and_SSC/SSC_samples/summer_SSC_turbidity_SAMPLES.csv', index_col=0, parse_dates=True)
sp_turb = pd.read_csv('../../turbidity_and_SSC/turbidity/spring_turbidity.csv', index_col=0, parse_dates=True)
sm_turb = pd.read_csv('../../turbidity_and_SSC/turbidity/summer_turbidity.csv', index_col=0, parse_dates=True)
q = pd.read_csv('../../shear_stress_and_sediment_transport/discharge/discharge_2023.csv', index_col=0, parse_dates=True)
VHF_spring = pd.read_csv('../../vertical_hyporheic_flux/full_vhf_timeseries/spring_VHF.csv', index_col=0, parse_dates=True)
VHF_summer = pd.read_csv('../../vertical_hyporheic_flux/full_vhf_timeseries/summer_VHF.csv', index_col=0, parse_dates=True)

# smooth the q data with a rolling mean of 10 measurements (for plotting purposes)
q = q.rolling(window=10, min_periods=1).mean()
# separate the spring and summer data
q_sp = q.loc['2023-03-21':'2023-06-20']
q_sm = q.loc['2023-06-20':'2023-09-19']
VHF_spring = VHF_spring.loc['2023-03-21':'2023-06-20']
VHF_summer = VHF_summer.loc['2023-06-20':'2023-09-19']

# drop nan values 
sp_sample_SSC = sp_sample_SSC.dropna()
sm_sample_SSC = sm_sample_SSC.dropna()
sp_turb = sp_turb.dropna()
sm_turb = sm_turb.dropna()
# deleting duplicates, in case there are any
sm_turb = sm_turb[~sm_turb.index.duplicated(keep='first')]
sp_turb = sp_turb[~sp_turb.index.duplicated(keep='first')]
sm_turb = sm_turb.sort_index()
sp_turb = sp_turb.sort_index()
# resample the data to 1 minute intervals and interpolate
sp_turb = sp_turb.resample('1min').interpolate()
sm_turb = sm_turb.resample('1min').interpolate()
# merge turbidity onto sample data on the dates
sp_sample_SSC = sp_sample_SSC.merge(sp_turb, on='Date_Time', how='left')
sm_sample_SSC = sm_sample_SSC.merge(sm_turb, on='Date_Time', how='left')

# input the turbidity threshold
spring_threshold = 9.33
summer_threshold = 5.35

# find spring exceedance regions
spring_exceeds = sp_turb['Turbidity (NTU)'] > spring_threshold
spring_regions = []
in_event = False
for i in range(len(spring_exceeds)):
    if spring_exceeds.iloc[i] and not in_event:
        start = sp_turb.index[i]
        in_event = True
    elif not spring_exceeds.iloc[i] and in_event:
        end = sp_turb.index[i]
        spring_regions.append((start, end))
        in_event = False
if in_event:
    spring_regions.append((start, sp_turb.index[-1]))

# find summer exceedance regions
summer_exceeds = sm_turb['Turbidity (FNU)'] > summer_threshold
summer_regions = []
in_event = False
for i in range(len(summer_exceeds)):
    if summer_exceeds.iloc[i] and not in_event:
        start = sm_turb.index[i]
        in_event = True
    elif not summer_exceeds.iloc[i] and in_event:
        end = sm_turb.index[i]
        summer_regions.append((start, end))
        in_event = False
if in_event:
    summer_regions.append((start, sm_turb.index[-1]))

# spring: discharge values at SSC sample times
spring_discharge_at_samples = q_sp.reindex(sp_sample_SSC.index, method='nearest')
# summer: discharge values at SSC sample times
summer_discharge_at_samples = q_sm.reindex(sm_sample_SSC.index, method='nearest')

# separate the spring and summer data
q_sp = q.loc['2023-04-08':'2023-05-15']
q_sm = q.loc['2023-07-01':'2023-09-19']
VHF_spring = VHF_spring.loc['2023-04-08':'2023-05-15']
VHF_summer = VHF_summer.loc['2023-07-01':'2023-09-19']
sp_sample_SSC = sp_sample_SSC.merge(sp_turb, on='Date_Time', how='inner')
sm_sample_SSC = sm_sample_SSC.merge(sm_turb, on='Date_Time', how='inner')
# spring: discharge values at SSC sample times
spring_discharge_at_samples = q_sp.reindex(sp_sample_SSC.index, method='nearest')
# summer: discharge values at SSC sample times
summer_discharge_at_samples = q_sm.reindex(sm_sample_SSC.index, method='nearest')

# PLOT 
fig, ax1 = plt.subplots(2, 1, figsize=(10, 4))

# common VHF y-limits across both seasons
vhf_spring = VHF_spring['T2'] * 86400
vhf_summer = VHF_summer['T2'] * 86400
vhf_min = min(vhf_spring.min(), vhf_summer.min())
vhf_max = max(vhf_spring.max(), vhf_summer.max())
pad = 0.05 * (vhf_max - vhf_min)


vhf_color = 'goldenrod'
discharge_color = 'steelblue'
### SPRING ##
# VHF
ax1[0].plot(VHF_spring.index, vhf_spring, color=vhf_color, label='VHF (m/day)', linewidth=2, alpha=0.8)
# discharge and Samples
ax2 = ax1[0].twinx()
ax2.set_ylabel('Discharge (m³/s)')
ax2.plot(q_sp.index, q_sp['Q'], label='Discharge (m³/s)', alpha=0.9, color=discharge_color)
ax2.scatter(sp_sample_SSC.index, spring_discharge_at_samples['Q'], c='dimgray', marker='o',
            s=15, alpha=0.9, label='SSC samples', zorder=5, edgecolor='black', linewidth=0.8)

# minimum duration to shade
min_event_duration = pd.Timedelta(minutes=25)
# keep only regions longer than threshold
spring_regions_plot = [
    (start, end) for start, end in spring_regions
    if (end - start) >= min_event_duration]
# plot only filtered regions
for start, end in spring_regions_plot:
    ax1[0].axvspan(start, end, color='gainsboro', alpha=1, zorder=0)


ax1[0].set_ylabel('VHF (m/day)')
ax1[0].set_ylim(vhf_min - pad, vhf_max + pad)
ax1[0].set_title('Spring')
ax1[0].grid(False)
ax2.grid(False)

### SUMMER ###
# VHF 
ax1[1].plot(VHF_summer.index, vhf_summer, color=vhf_color, label='VHF (m/day)', linewidth=2, alpha=0.8)
# discharge and Samples
ax2 = ax1[1].twinx()
ax2.set_ylabel('Discharge (m³/s)')
ax2.plot(q_sm.index, q_sm['Q'], label='Discharge (m³/s)', alpha=0.9, color=discharge_color)
ax2.scatter(sm_sample_SSC.index, summer_discharge_at_samples['Q'], c='dimgray', marker='o',
            s=15, alpha=0.9, label='SSC samples', zorder=5, edgecolor='black', linewidth=0.8)
# averaging periods highlighted
for start, end in summer_regions:
    ax1[1].axvspan(start, end, color='gainsboro', alpha=1, zorder=0)
ax1[1].set_ylabel('VHF (m/day)')
ax1[1].set_ylim(vhf_min - pad, vhf_max + pad)
ax1[1].set_title('Summer')
ax1[1].grid(False)
ax2.grid(False)

# legend handles for the shared legend
legend_vhf = Line2D([0], [0], color=vhf_color, lw=2, label='VHF (m/day)')
legend_q = Line2D([0], [0], color=discharge_color, lw=2, label='Discharge (m³/s)')
legend_exceed = Patch(facecolor='silver', edgecolor='none', alpha=0.5,
                        label='Suspended sediment transport periods (h)')
legend_ssc = Line2D([0], [0], marker='o', linestyle='None',
                    markerfacecolor='dimgray', markeredgecolor='black',
                    markersize=5, label='SSC samples')
# plot legend
fig.legend(handles=[legend_q, legend_vhf, legend_exceed, legend_ssc], loc='lower center',
    ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.05))
plt.tight_layout()
plt.subplots_adjust(bottom=0.18)

# adding time in suspension text
ax1[0].text(0.75, 0.95, f"Total suspension time: 215.2 h", transform=ax1[0].transAxes,
    va="top", ha="left", fontsize=10, bbox=dict(facecolor="white", alpha=0.5, edgecolor="none"))
ax1[1].text(0.75, 0.95, f"Total suspension time: 62.8 h", transform=ax1[1].transAxes, 
    va="top", ha="left", fontsize=10, bbox=dict(facecolor="white", alpha=0.5, edgecolor="none"))

plt.tight_layout()
plt.show()
