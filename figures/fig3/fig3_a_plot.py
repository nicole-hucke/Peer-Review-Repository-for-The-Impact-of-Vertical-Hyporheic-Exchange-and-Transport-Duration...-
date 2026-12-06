import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import seaborn as sns

# import data
spring_durations = pd.read_csv('../../shear_stress_and_sediment_transport/transport_durations/spring_transport_durations.csv')
summer_durations = pd.read_csv('../../shear_stress_and_sediment_transport/transport_durations/summer_transport_durations.csv')

# map each transport-mode column to a common plotting schema: ['size', 'class', 'time']
def to_plot_df(df, time_col):
    out = df[['size', 'class', time_col]].copy()
    out = out.rename(columns={time_col: 'time'})
    return out.sort_values('size')

# build mode + season dataframes from imported CSVs
suspended_spring_times = to_plot_df(spring_durations, 'time_in_suspension')
suspended_summer_times = to_plot_df(summer_durations, 'time_in_suspension')
mixed_spring_times = to_plot_df(spring_durations, 'time_as_mixed_load')
mixed_summer_times = to_plot_df(summer_durations, 'time_as_mixed_load')
bedload_spring_times = to_plot_df(spring_durations, 'time_as_bedload')
bedload_summer_times = to_plot_df(summer_durations, 'time_as_bedload')

# define class boundaries and labels
bins = [0, 2, 63, 850, 2000]
labels = ['Clay', 'Silt', 'Fine Sand', 'Coarse Sand']

def summarize_transport_times(df):
    """
    calculate mean times per grain size class in a dataframe with columns ['size', 'time', 'class'] 
    """
    # assign classes based on size
    df = df.copy()
    #df['class'] = pd.cut(df['size'], bins=bins, labels=labels, right=False)
    # group by class and calculate the mean transport time
    summary = df.groupby('class')['time'].mean().reindex(labels)
    return summary

# calculate mean transport times for each season grain size class
suspended_spring = summarize_transport_times(suspended_spring_times)
suspended_summer = summarize_transport_times(suspended_summer_times)
mixed_spring = summarize_transport_times(mixed_spring_times)
mixed_summer = summarize_transport_times(mixed_summer_times)
bedload_spring = summarize_transport_times(bedload_spring_times)
bedload_summer = summarize_transport_times(bedload_summer_times)

#### figure 3a: cumulative transport times by grain size class and season
sns.set(style='whitegrid')

# class order for grouped bars
grain_classes = ['Clay', 'Silt', 'Fine Sand', 'Coarse Sand']
# helper: summarize one transport-time column to mean time by class
def summarize_from_col(df, time_col, classes):
    return df.groupby('class')[time_col].mean().reindex(classes)
# build summary series directly from imported CSV-format data
suspended_spring = summarize_from_col(spring_durations, 'time_in_suspension', grain_classes)
suspended_summer = summarize_from_col(summer_durations, 'time_in_suspension', grain_classes)
mixed_spring = summarize_from_col(spring_durations, 'time_as_mixed_load', grain_classes)
mixed_summer = summarize_from_col(summer_durations, 'time_as_mixed_load', grain_classes)

# store data in a dictionary for easier access
transport_times = {
    ('Spring', 'Suspension'): suspended_spring,
    ('Summer', 'Suspension'): suspended_summer,
    ('Spring', 'Mixed'): mixed_spring,
    ('Summer', 'Mixed'): mixed_summer,
}
# define plotting style
modes = ['Suspension', 'Mixed']
seasons = ['Spring', 'Summer']
season_colors = {'Spring': 'teal', 'Summer': 'orange'}
hatches = {'Suspension': '', 'Mixed': '//'}
mode_initials = {'Suspension': 'S', 'Mixed': 'M'}

### PLOT ###
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 5), gridspec_kw={'height_ratios': [1, 2]})
fig.subplots_adjust(hspace=0.05)
# axis break limits
break_min = 100
break_max = 150
# set y-axis limits for the broken parts
ax1.set_ylim(break_max, 300)  # upper part of the y-axis
ax2.set_ylim(0, break_min)    # lower part of the y-axis
# hide spines and ticks to create the break effect
ax1.spines['bottom'].set_visible(False)
ax2.spines['top'].set_visible(False)
ax1.xaxis.set_visible(False)
# add diagonal lines to indicate the break
d = .008  # how big to make the diagonal lines in axes coordinates
kwargs = dict(transform=ax1.transAxes, color='lightgray', clip_on=False, linewidth=1)
ax1.plot((-d, +d), (-d, +d), **kwargs)        # top-left diagonal
ax1.plot((1 - d, 1 + d), (-d, +d), **kwargs)  # top-right diagonal
kwargs.update(transform=ax2.transAxes)  # switch to the bottom axes
ax2.plot((-d, +d), (1 - d, 1 + d), **kwargs)  # bottom-left diagonal
ax2.plot((1 - d, 1 + d), (1 - d, 1 + d), **kwargs)  # bottom-right diagonal
x = np.arange(len(grain_classes))
num_subgroups = len(modes) * len(seasons)
group_width = 0.8
bar_width = group_width / num_subgroups

# list to track labels for the legend to avoid duplicates
legend_labels = []

for i, season in enumerate(seasons):
    for j, mode in enumerate(modes):
        times = transport_times[(season, mode)].reindex(grain_classes).fillna(0).values
        # calculate the new offset based on season and mode index
        offset = (i * len(modes) + j) * bar_width - group_width / 2 + bar_width / 2
        xpos = x + offset
        label_text = f'{season} - {mode}'
        if label_text not in legend_labels:
            legend_labels.append(label_text)

        ax1.bar(
            xpos,
            times,
            width=bar_width,
            color=season_colors[season],
            hatch=hatches[mode],
            edgecolor='black',
            label=label_text,
            alpha=0.95
        )

        ax2.bar(
            xpos,
            times,
            width=bar_width,
            color=season_colors[season],
            hatch=hatches[mode],
            edgecolor='black',
            alpha=0.95
        )
        # add text labels on top of the bars
        for k, time in enumerate(times):
            text_x = xpos[k]
            text_y = time

            # if time is zero, set a small offset for the text
            if time == 0:
                text_y = 0.2

            if time >= break_max:
                ax1.text(
                    text_x,
                    text_y,
                    mode_initials[mode],
                    ha='center',
                    va='bottom',
                    fontsize=10
                )
            else:
                ax2.text(
                    text_x,
                    text_y,
                    mode_initials[mode],
                    ha='center',
                    va='bottom',
                    fontsize=10
                )

# grid lines
ax1.grid(True, which='both', linestyle='--', linewidth=0.5)
ax1.xaxis.grid(False)
ax2.grid(True, which='both', linestyle='--', linewidth=0.5)
ax2.xaxis.grid(False)
# set x-ticks and labels on the bottom subplot (ax2)
ax2.set_xticks(x)
ax2.set_xticklabels(grain_classes)
ax2.set_xlabel('Grain Size Class')
# set y axis
fig.supylabel('Mean Cumulative Transport Time (hours)')
# create legend elements for hatches (modes) and colors (seasons)
# hatch legend
hatch_legend_elements = [
    Patch(facecolor='lightgray', hatch=hatches[mode], edgecolor='black', label=mode) for mode in modes
]
fig.legend(handles=hatch_legend_elements, title='Transport Mode', loc='upper center', bbox_to_anchor=(0.35, 1.12), ncol=len(modes))
# season legend
season_legend_elements = [
    Patch(facecolor=season_colors[season], edgecolor='black', label=season) for season in seasons
]
fig.legend(handles=season_legend_elements, title='Season', loc='upper center', bbox_to_anchor=(0.65, 1.12), ncol=len(seasons))

plt.tight_layout()
plt.show()







### Supporting Information Plot S7: transport times of individual grain size class by season

# function to plot each subplot
def subplot_season(ax, df, season_label, color, markers):
    # first, sort the entire dataframe by size to ensure proper line connection
    df_sorted = df.sort_values('size')
    # draw one continuous line connecting all points in size order
    ax.plot(
        df_sorted['size'],
        df_sorted['time'],
        color=color,
        linestyle='-',
        linewidth=2,
        alpha=0.5,
        zorder=2
    )
    
    # scatter points with different markers for each grain class
    for grain_class, marker in markers.items():
        class_df = df[df['class'] == grain_class]
        if not class_df.empty: 
            ax.scatter(
                class_df['size'],
                class_df['time'],
                color=color,
                marker=marker,
                s=60,
                edgecolor='black',
                linewidth=1,
                zorder=3
            )

# map each transport-mode column to a common plotting schema: ['size', 'class', 'time']
def to_plot_df(df, time_col):
    out = df[['size', 'class', time_col]].copy()
    out = out.rename(columns={time_col: 'time'})
    return out.sort_values('size')

# build mode + season dataframes from imported CSVs
suspended_spring_times = to_plot_df(spring_durations, 'time_in_suspension')
suspended_summer_times = to_plot_df(summer_durations, 'time_in_suspension')
mixed_spring_times = to_plot_df(spring_durations, 'time_as_mixed_load')
mixed_summer_times = to_plot_df(summer_durations, 'time_as_mixed_load')
bedload_spring_times = to_plot_df(spring_durations, 'time_as_bedload')
bedload_summer_times = to_plot_df(summer_durations, 'time_as_bedload')

# color and marker mapping
season_colors = {'Spring': 'teal', 'Summer': 'orange'}
markers = {'Clay': 's', 'Silt': '^', 'Fine Sand': 'o', 'Coarse Sand': 'D'}
sns.set_style('whitegrid')


## PLOT ## 
fig, axes = plt.subplots(1, 3, figsize=(10, 4.5), sharey=True)

# set the same x-axis limits for all subplots
x_min = 0.1
x_max = 5000
for ax in axes:
    ax.set_xlim(x_min, x_max)

# suspension load plot (left)
ax = axes[0]
for boundary in [2, 63, 850]:
    ax.axvline(x=boundary, color='lightgray', linestyle='--', linewidth=2, zorder=1)
subplot_season(ax, suspended_spring_times, 'Spring', season_colors['Spring'], markers)
subplot_season(ax, suspended_summer_times, 'Summer', season_colors['Summer'], markers)
ax.set_xlabel('Grain Size (µm)')
ax.set_ylabel('Time (hours)')
ax.set_title(r'Time as Suspended Load' + '\n' + r'($u*/w_{s}$ > 3.33)')
ax.set_xscale('log')
ax.xaxis.grid(False)

# mixed plot (middle)
ax = axes[1]
for boundary in [2, 63, 850]:
    ax.axvline(x=boundary, color='lightgray', linestyle='--', linewidth=2, zorder=1)
subplot_season(ax, mixed_spring_times, 'Spring', season_colors['Spring'], markers)
subplot_season(ax, mixed_summer_times, 'Summer', season_colors['Summer'], markers)
ax.set_xlabel('Grain Size (µm)')
ax.set_title(r'Time as Mixed Load' + '\n' + r'(0.33 < $u*/w_{s}$ < 3.33)')
ax.set_xscale('log')
ax.xaxis.grid(False)

# bedload plot (right)
ax = axes[2]
for boundary in [2, 63, 850]:
    ax.axvline(x=boundary, color='lightgray', linestyle='--', linewidth=2, zorder=1)
subplot_season(ax, bedload_spring_times, 'Spring', season_colors['Spring'], markers)
subplot_season(ax, bedload_summer_times, 'Summer', season_colors['Summer'], markers)
ax.set_xlabel('Grain Size (µm)')
ax.set_title(r'Time as Bed Load' + '\n' + r'($\tau_m/\tau_c < 1$)')
ax.set_xscale('log')
ax.xaxis.grid(False)

plt.tight_layout(rect=[0, 0.15, 1, 1])  # leave space at the bottom for legends

# legends at the bottom
season_legend = [
    Line2D([0], [0], marker='o', color='w', label=season,
           markerfacecolor=color, markeredgecolor='black', markersize=8)
    for season, color in season_colors.items()
]
class_legend = [
    Line2D([0], [0], marker=marker, color='w', label=grain_class,
           markerfacecolor='gray', markersize=8)
    for grain_class, marker in markers.items()
]

fig.legend(handles=season_legend, title='Season', loc='lower center', bbox_to_anchor=(0.27, 0.05), ncol=len(season_legend))
fig.legend(handles=class_legend, title='Grain Size Class', loc='lower center', bbox_to_anchor=(0.62, 0.05), ncol=len(class_legend))
plt.show()




















# plotting functions

# function to plot each subplot
def subplot_season(ax, df, season_label, color, markers):
    # first, sort the entire dataframe by size to ensure proper line connection
    df_sorted = df.sort_values('size')
    # draw one continuous line connecting all points in size order
    ax.plot(
        df_sorted['size'],
        df_sorted['time'],
        color=color,
        linestyle='-',
        linewidth=2,
        alpha=0.5,
        zorder=2
    )
    
    # scatter points with different markers for each grain class
    for grain_class, marker in markers.items():
        class_df = df[df['class'] == grain_class]
        if not class_df.empty: 
            ax.scatter(
                class_df['size'],
                class_df['time'],
                color=color,
                marker=marker,
                s=60,
                edgecolor='black',
                linewidth=1,
                zorder=3
            )

