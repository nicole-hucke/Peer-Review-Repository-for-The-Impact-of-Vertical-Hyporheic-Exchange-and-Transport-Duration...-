import matplotlib.pyplot as plt
import matplotlib.patheffects as path_effects
import matplotlib.cm as cm
import seaborn as sns
import numpy as np
import pandas as pd

# importing data
water_SM = pd.read_csv('../../water_column_and_bedload_samples/SM23_water_column_GSD.csv')
water_SP = pd.read_csv('../../water_column_and_bedload_samples/SP23_water_column_GSD.csv')
trap_SM = pd.read_csv('../../sediment_traps/trap_GSDs/SM23_trap_GSD_LISST.csv')
trap_SP = pd.read_csv('../../sediment_traps/trap_GSDs/SP23_trap_GSD_LISST.csv')
trap_SM_full = pd.read_csv('../../sediment_traps/trap_GSDs/SM23_trap_full_interp_GSD.csv')
trap_SP_full = pd.read_csv('../../sediment_traps/trap_GSDs/SP23_trap_full_interp_GSD.csv')
bedload = pd.read_csv('../../water_column_and_bedload_samples/bedload_interp_GSD.csv')

# getting information
grain_sizes = np.array(water_SM.iloc[:, 0]) # LISST grain sizes
grain_sizes_full = np.array(trap_SM_full.iloc[:, 0]) # full grain sizes
water_SM_array = np.array(water_SM.iloc[:, 1:]) # spring water column
water_SP_array = np.array(water_SP.iloc[:, 1:]) # summer water column
trap_SM_array = np.array(trap_SM.iloc[:, 1:]) # spring sediment traps
trap_SP_array = np.array(trap_SP.iloc[:, 1:]) # summer sediment traps
trap_SM_full_array = np.array(trap_SM_full.iloc[:, 1:]) # full sediment traps
trap_SP_full_array = np.array(trap_SP_full.iloc[:, 1:]) # full sediment traps
bedload_grain_sizes = np.array(bedload.iloc[:, 0]) # bedload grain sizes
bedload_array = np.array(bedload.iloc[:, 1:]) # bedload sediment traps
# keep only closed traps
trap_SM_array = trap_SM_array[:, np.array([col.endswith(('A', 'D')) for col in trap_SM.columns[1:]])]
trap_SP_array = trap_SP_array[:, np.array([col.endswith(('A', 'D')) for col in trap_SP.columns[1:]])]
trap_SM_full_array = trap_SM_full_array[:, np.array([col.endswith(('A_interpolated', 'D_interpolated')) for col in trap_SM_full.columns[1:]])]
trap_SP_full_array = trap_SP_full_array[:, np.array([col.endswith(('A_interpolated', 'D_interpolated')) for col in trap_SP_full.columns[1:]])]
# also keep grain size column
trap_SM = trap_SM.loc[:, (trap_SM.columns == trap_SM.columns[0]) | trap_SM.columns.str.endswith(('A', 'D'))]
trap_SP = trap_SP.loc[:, (trap_SP.columns == trap_SP.columns[0]) | trap_SP.columns.str.endswith(('A', 'D'))]
trap_SM_full = trap_SM_full.loc[:, (trap_SM_full.columns == trap_SM_full.columns[0]) | trap_SM_full.columns.str.endswith(('A_interpolated', 'D_interpolated'))]
trap_SP_full = trap_SP_full.loc[:, (trap_SP_full.columns == trap_SP_full.columns[0]) | trap_SP_full.columns.str.endswith(('A_interpolated', 'D_interpolated'))]

# transforming all PDF data to CDF 
# use axis=0 to cumsum down the rows (across grain sizes) for each sample
water_SM_cdf_array = water_SM_array.cumsum(axis=0)
water_SP_cdf_array = water_SP_array.cumsum(axis=0)
trap_SM_cdf_array = trap_SM_array.cumsum(axis=0)
trap_SP_cdf_array = trap_SP_array.cumsum(axis=0)
trap_SM_full_cdf_array = trap_SM_full_array.cumsum(axis=0)
trap_SP_full_cdf_array = trap_SP_full_array.cumsum(axis=0)
bedload_cdf_array = bedload_array.cumsum(axis=0)
# create DataFrames with grain sizes as the first column
water_SM_cdf = pd.DataFrame(water_SM_cdf_array, columns=water_SM.columns[1:]) 
water_SP_cdf = pd.DataFrame(water_SP_cdf_array, columns=water_SP.columns[1:])
trap_SM_cdf = pd.DataFrame(trap_SM_cdf_array, columns=trap_SM.columns[1:])
trap_SP_cdf = pd.DataFrame(trap_SP_cdf_array, columns=trap_SP.columns[1:])
trap_SM_full_cdf = pd.DataFrame(trap_SM_full_cdf_array, columns=trap_SM_full.columns[1:])
trap_SP_full_cdf = pd.DataFrame(trap_SP_full_cdf_array, columns=trap_SP_full.columns[1:])
bedload_cdf = pd.DataFrame(bedload_cdf_array, columns=bedload.columns[1:])
# insert grain sizes as first column
water_SM_cdf.insert(0, water_SM.columns[0], grain_sizes) 
water_SP_cdf.insert(0, water_SP.columns[0], grain_sizes)
trap_SM_cdf.insert(0, trap_SM.columns[0], grain_sizes)
trap_SP_cdf.insert(0, trap_SP.columns[0], grain_sizes)
trap_SM_full_cdf.insert(0, trap_SM_full.columns[0], grain_sizes_full)
trap_SP_full_cdf.insert(0, trap_SP_full.columns[0], grain_sizes_full)
bedload_cdf.insert(0, bedload.columns[0], bedload_grain_sizes)

# calculating max, avg and min GSDs of the water columns
water_SP_cdf["max"] = pd.DataFrame(np.max(water_SP_cdf_array, axis=1))
water_SP_cdf["avg"] = pd.DataFrame(np.mean(water_SP_cdf_array, axis=1))
water_SP_cdf["min"] = pd.DataFrame(np.min(water_SP_cdf_array, axis=1))
water_SP_cdf["std"] = pd.DataFrame(np.std(water_SP_cdf_array, axis=1))
water_SP_cdf['d90'] = pd.DataFrame(np.percentile(water_SP_cdf_array, 90, axis=1))
water_SP_cdf['d10'] = pd.DataFrame(np.percentile(water_SP_cdf_array, 10, axis=1))
water_SM_cdf["max"] = pd.DataFrame(np.max(water_SM_cdf_array, axis=1))
water_SM_cdf["avg"] = pd.DataFrame(np.mean(water_SM_cdf_array, axis=1))
water_SM_cdf["min"] = pd.DataFrame(np.min(water_SM_cdf_array, axis=1))
water_SM_cdf["std"] = pd.DataFrame(np.std(water_SM_cdf_array, axis=1))
water_SM_cdf['d90'] = pd.DataFrame(np.percentile(water_SM_cdf_array, 90, axis=1))
water_SM_cdf['d10'] = pd.DataFrame(np.percentile(water_SM_cdf_array, 10, axis=1))
# calculating max, avg and min GSDs of the traps
trap_SP_cdf['max'] = pd.DataFrame(np.max(trap_SP_cdf_array, axis=1))
trap_SP_cdf['avg'] = pd.DataFrame(np.mean(trap_SP_cdf_array, axis=1))
trap_SP_cdf['min'] = pd.DataFrame(np.min(trap_SP_cdf_array, axis=1))
trap_SP_cdf["std"] = pd.DataFrame(np.std(trap_SP_cdf_array, axis=1))
trap_SP_cdf['d90'] = pd.DataFrame(np.percentile(trap_SP_cdf_array, 90, axis=1))
trap_SP_cdf['d10'] = pd.DataFrame(np.percentile(trap_SP_cdf_array, 10, axis=1))
trap_SM_cdf['max'] = pd.DataFrame(np.max(trap_SM_cdf_array, axis=1))
trap_SM_cdf['avg'] = pd.DataFrame(np.mean(trap_SM_cdf_array, axis=1))
trap_SM_cdf['min'] = pd.DataFrame(np.min(trap_SM_cdf_array, axis=1))
trap_SM_cdf["std"] = pd.DataFrame(np.std(trap_SM_cdf_array, axis=1))
trap_SM_cdf['d90'] = pd.DataFrame(np.percentile(trap_SM_cdf_array, 90, axis=1))
trap_SM_cdf['d10'] = pd.DataFrame(np.percentile(trap_SM_cdf_array, 10, axis=1))
# calculating max, avg and min GSDs of the full traps (must use CDF arrays)
trap_SP_full_cdf['max'] = pd.DataFrame(np.max(trap_SP_full_cdf_array, axis=1))
trap_SP_full_cdf['avg'] = pd.DataFrame(np.mean(trap_SP_full_cdf_array, axis=1))
trap_SP_full_cdf['min'] = pd.DataFrame(np.min(trap_SP_full_cdf_array, axis=1))
trap_SP_full_cdf['std'] = pd.DataFrame(np.std(trap_SP_full_cdf_array, axis=1))
trap_SP_full_cdf['d90'] = pd.DataFrame(np.percentile(trap_SP_full_cdf_array, 90, axis=1))
trap_SP_full_cdf['d10'] = pd.DataFrame(np.percentile(trap_SP_full_cdf_array, 10, axis=1))
trap_SM_full_cdf['max'] = pd.DataFrame(np.max(trap_SM_full_cdf_array, axis=1))
trap_SM_full_cdf['avg'] = pd.DataFrame(np.mean(trap_SM_full_cdf_array, axis=1))
trap_SM_full_cdf['min'] = pd.DataFrame(np.min(trap_SM_full_cdf_array, axis=1))
trap_SM_full_cdf['std'] = pd.DataFrame(np.std(trap_SM_full_cdf_array, axis=1))
trap_SM_full_cdf['d90'] = pd.DataFrame(np.percentile(trap_SM_full_cdf_array, 90, axis=1))
trap_SM_full_cdf['d10'] = pd.DataFrame(np.percentile(trap_SM_full_cdf_array, 10, axis=1))
# calculating max, avg and min GSDs of the bedload (must use CDF array)
bedload_cdf['max'] = pd.DataFrame(np.max(bedload_cdf_array, axis=1))
bedload_cdf['avg'] = pd.DataFrame(np.mean(bedload_cdf_array, axis=1))
bedload_cdf['min'] = pd.DataFrame(np.min(bedload_cdf_array, axis=1))
bedload_cdf['std'] = pd.DataFrame(np.std(bedload_cdf_array, axis=1))
bedload_cdf['d90'] = pd.DataFrame(np.percentile(bedload_cdf_array, 90, axis=1))
bedload_cdf['d10'] = pd.DataFrame(np.percentile(bedload_cdf_array, 10, axis=1))



# seasonal grain size distribution subplots 
sns.set(style='whitegrid')
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 5))
water_color = '#27278F'
fine_trap_color = '#A8B560'
full_trap_color = '#767D12'
bedload_color= '#726AB4'

# spring plot (left subplot)
ax1.fill_between(water_SP_cdf['Size '], water_SP_cdf['d10'], water_SP_cdf['d90'], color=water_color, alpha=0.2)
ax1.fill_between(bedload_grain_sizes, bedload_cdf['d10'], bedload_cdf['d90'], color=bedload_color, alpha=0.2)
ax1.fill_between(grain_sizes, trap_SP_cdf['d10'], trap_SP_cdf['d90'], color=fine_trap_color, alpha=0.3)
ax1.fill_between(grain_sizes_full, trap_SP_full_cdf['d10'], trap_SP_full_cdf['d90'], color=full_trap_color, alpha=0.3)
line1 = ax1.plot(water_SP_cdf['Size '], water_SP_cdf['avg'], color=water_color, linewidth=2, linestyle='solid', label='Water Column Average')[0]
line2 = ax1.plot(bedload_grain_sizes, bedload_cdf['avg'], color=bedload_color, linewidth=2, linestyle=(0, (5, 3, 1, 3)), label='Bedload Average')[0] # dash-dot
line3 = ax1.plot(grain_sizes, trap_SP_cdf['avg'], color=fine_trap_color, linewidth=2, linestyle=(0, (1, 3)), label='Fine Trap Average (<500µm)')[0] #  dotted
line4 = ax1.plot(grain_sizes_full, trap_SP_full_cdf['avg'], color=full_trap_color, linewidth=2, linestyle=(0, (5, 3)), label='Total Trap Average (All sizes)')[0] #  dashed
for line in [line1, line2, line3, line4]:
    line.set_path_effects([path_effects.Stroke(linewidth=2.5, foreground='darkslategrey', capstyle='round'), path_effects.Normal()])
    line.set_solid_capstyle('round')
    line.set_solid_joinstyle('round')
    line.set_dash_capstyle('round')
    line.set_dash_joinstyle('round')
ax1.set_title('Spring', fontsize=16)
ax1.set_xlabel('Grain size (µm)', fontsize=13)
ax1.set_ylabel('Cumulative Probability', fontsize=14)
ax1.set_xscale('log') 
ax1.set_ylim(bottom=0)
ax1.grid(True, which='both', linestyle='--', linewidth=0.5)

# summer plot (right subplot)
ax2.fill_between(water_SM_cdf['Size'], water_SM_cdf['d10'], water_SM_cdf['d90'], color=water_color, alpha=0.2)
ax2.fill_between(grain_sizes, trap_SM_cdf['d10'], trap_SM_cdf['d90'], color=fine_trap_color, alpha=0.25)
ax2.fill_between(grain_sizes_full, trap_SM_full_cdf['d10'], trap_SM_full_cdf['d90'], color=full_trap_color, alpha=0.25)
line5 = ax2.plot(water_SM_cdf['Size'], water_SM_cdf['avg'], color=water_color, linewidth=2, linestyle='solid')[0]
line6 = ax2.plot(grain_sizes, trap_SM_cdf['avg'], color=fine_trap_color, linewidth=2, linestyle=(0, (1, 3)))[0] #  dotted
line7 = ax2.plot(grain_sizes_full, trap_SM_full_cdf['avg'], color=full_trap_color, linewidth=2, linestyle=(0, (5, 3)))[0] #  dashed
for line in [line5, line6, line7]:
    line.set_path_effects([path_effects.Stroke(linewidth=2.5, foreground='darkslategrey', capstyle='round'), path_effects.Normal()])
    line.set_solid_capstyle('round')
    line.set_solid_joinstyle('round')
    line.set_dash_capstyle('round')
    line.set_dash_joinstyle('round')
ax2.set_title('Summer', fontsize=16)
ax2.set_xlabel('Grain size, D (µm)', fontsize=13)
#ax2.set_ylabel('Cumulative Probability', fontsize=12)
ax2.set_xscale('log') 
ax2.set_ylim(bottom=0)
ax2.grid(True, which='both', linestyle='--', linewidth=0.5)

# horizontal axes having the same limits 
# after plotting and before legend
x_min = min(water_SP_cdf['Size '].min(),
        water_SM_cdf['Size'].min(),
        grain_sizes.min(),
        grain_sizes_full.min(),
        bedload_grain_sizes.min())
x_max = max(water_SP_cdf['Size '].max(),
        water_SM_cdf['Size'].max(),
        grain_sizes.max(),
        grain_sizes_full.max(),
        bedload_grain_sizes.max())

# guard for log-scale (must be > 0)
x_min = max(x_min, 1e-12)
ax1.set_xlim(x_min, x_max)
ax2.set_xlim(x_min, x_max)

# create a single legend at the bottom for both plots
# get handles and labels from both subplots
handles1, labels1 = ax1.get_legend_handles_labels()
handles2, labels2 = ax2.get_legend_handles_labels()

# combine and remove duplicates while preserving order
handles_dict = {}
labels_dict = {}
for h, l in zip(handles1 + handles2, labels1 + labels2):
    if l not in labels_dict:
        handles_dict[l] = h
        labels_dict[l] = l

# create legend at bottom center
fig.legend(handles_dict.values(), labels_dict.keys(), 
           loc='lower center', bbox_to_anchor=(0.5, -0.12), 
           ncol=2, frameon=True, fontsize=12, edgecolor='gainsboro', facecolor='white')

plt.tight_layout()
plt.subplots_adjust(bottom=0.15) 
plt.show()