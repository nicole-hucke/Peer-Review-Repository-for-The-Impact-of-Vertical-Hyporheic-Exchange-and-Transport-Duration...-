import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy.stats import linregress

# load the data and drop NaNs
SM23_avg = pd.read_csv('../../sediment_traps/SM23_ratio_vs_avgVHF.csv').dropna()
SP23_avg = pd.read_csv('../../sediment_traps/SP23_ratio_vs_avgVHF.csv').dropna()

def plot_with_r2(ax, x, y, data, color, label=None, marker='o'):
    sns.set_style("whitegrid")
    sns.regplot(x=x, y=y, data=data, ax=ax, color=color, ci=None, truncate=False,
                marker=marker, line_kws={'linewidth': 1.5}, 
                scatter_kws={'edgecolor': 'black', 'linewidths': 1, 'zorder':5}, label=label)
    
    # drop NaNs to avoid errors in regression
    x_vals = data[x]
    y_vals = data[y]
    valid = x_vals.notna() & y_vals.notna()
    slope, intercept, r_value, p_value, std_err = linregress(x_vals[valid], y_vals[valid])
    
    r_squared = r_value ** 2
    return r_squared, p_value

# create plot
sns.set_style("whitegrid")
fig, axs = plt.subplots(2, 2, figsize=(6, 6))
ax1, ax2, ax3, ax4 = axs.flatten()
x_limits = (-0.4, 0.4)

# coarse sand
r2_sm23_CS, p_sm23_CS = plot_with_r2(ax1, 'flux', 'CS', SM23_avg, color='orange')
r2_sp23_CS, p_sp23_CS = plot_with_r2(ax1, 'flux', 'CS', SP23_avg, color='teal', marker='^')
ax1.set_xlim(x_limits)
ax1.set_title('(a)  Coarse Sand', fontsize=12)

# fine sand
r2_sm23_FS, p_sm23_FS = plot_with_r2(ax2, 'flux', 'FS', SM23_avg, color='orange')
r2_sp23_FS, p_sp23_FS = plot_with_r2(ax2, 'flux', 'FS', SP23_avg, color='teal', marker='^')
ax2.set_xlim(x_limits)
ax2.set_title('(b)  Fine Sand', fontsize=12)

# silt
r2_sm23_S, p_sm23_S = plot_with_r2(ax3, 'flux', 'S', SM23_avg, color='orange')
r2_sp23_S, p_sp23_S = plot_with_r2(ax3, 'flux', 'S', SP23_avg, color='teal', marker='^')
ax3.set_xlim(x_limits)
ax3.set_title('(c)  Silt', fontsize=12)

# clay
r2_sm23_C, p_sm23_C = plot_with_r2(ax4, 'flux', 'C', SM23_avg, color='orange')
r2_sp23_C, p_sp23_C = plot_with_r2(ax4, 'flux', 'C', SP23_avg, color='teal', marker='^')
ax4.set_xlim(x_limits)
ax4.set_title('(d)  Clay', fontsize=12)

# format all axes
for ax in [ax1, ax2, ax3, ax4]:
    ax.axhline(0, color='black', lw=0.2)
    ax.axvline(0, color='black', lw=0.2)
    ax.set_ylim(-1.1, 1.15)
    ax.set_xlabel('Vertical Hyporheic Flux (m/day)')
    ax.set_ylabel(r'$\mathrm{W}_{\mathrm{VHF}} / \mathrm{W}_{\mathrm{ODE}}$')
    ax.grid(alpha=0.5)
plt.tight_layout()

# print the p-values:
print("P-values for linear regressions:")
print(f"Coarse Sand (Summer): {p_sm23_CS}, R2: {r2_sm23_CS}")
print(f"Coarse Sand (Spring): {p_sp23_CS}, R2: {r2_sp23_CS}")
print(f"Fine Sand (Summer): {p_sm23_FS}, R2: {r2_sm23_FS}")
print(f"Fine Sand (Spring): {p_sp23_FS}, R2: {r2_sp23_FS}")
print(f"Silt (Summer): {p_sm23_S}, R2: {r2_sm23_S}")
print(f"Silt (Spring): {p_sp23_S}, R2: {r2_sp23_S}")
print(f"Clay (Summer): {p_sm23_C}, R2: {r2_sm23_C}")
print(f"Clay (Spring): {p_sp23_C}, R2: {r2_sp23_C}")

plt.show()



