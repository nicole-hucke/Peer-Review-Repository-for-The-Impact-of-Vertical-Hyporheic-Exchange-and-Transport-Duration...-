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

# total sediment trap ratios to VHF plot:
sns.set_style("whitegrid")
fig, ax = plt.subplots(1, 1, figsize=(3.8, 3.8))
x_limits = (-0.4, 0.4)

r2_sm23, pval_sm23 = plot_with_r2(ax, 'flux', 'total', SM23_avg, color='orange', label='Summer')
r2_sp23, pval_sp23 = plot_with_r2(ax, 'flux', 'total', SP23_avg, color='teal', label='Spring', marker='^')
ax.set_xlim(x_limits)
ax.set_title('(a) Total Trap Sediment')

ax.axhline(0, color='black', lw=0.2)
ax.axvline(0, color='black', lw=0.2)
ax.set_ylim(-1.1, 1.1)
ax.set_xlabel('Vertical Hyporheic Flux (m/day)')
ax.set_ylabel(r'$\mathrm{W}_{\mathrm{VHF}} / \mathrm{W}_{\mathrm{ODE}}$')
ax.grid(alpha=0.5)

ax.legend(bbox_to_anchor=(0.75, -0.2), ncol=2, fontsize=8, frameon=True)
plt.tight_layout()

# print the p-values:
print("P-values for linear regressions:")
print(f"Avg Total Sediment (Summer): {pval_sm23}")
print(f"R-squared (Summer): {r2_sm23:.3f}")
print(f"Avg Total Sediment (Spring): {pval_sp23}")
print(f"R-squared (Spring): {r2_sp23:.3f}")

plt.show()



