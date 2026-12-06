import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy.stats import linregress

# import the data, and make first column the index 
sp_sample_SSC = pd.read_csv('SSC_samples/spring_SSC_turbidity_SAMPLES.csv', index_col=0, parse_dates=True)
sm_sample_SSC = pd.read_csv('SSC_samples/summer_SSC_turbidity_SAMPLES.csv', index_col=0, parse_dates=True)
turbidity_spring = pd.read_csv('turbidity/spring_turbidity.csv', index_col=0, parse_dates=True)
turbidity_summer = pd.read_csv('turbidity/summer_turbidity.csv', index_col=0, parse_dates=True)

# drop nan values 
sp_sample_SSC = sp_sample_SSC.dropna()
sm_sample_SSC = sm_sample_SSC.dropna()
turbidity_spring = turbidity_spring.dropna()
turbidity_summer = turbidity_summer.dropna()
# remove duplicates and sort by index
turbidity_summer = turbidity_summer[~turbidity_summer.index.duplicated(keep='first')]
turbidity_summer = turbidity_summer.sort_index()
# spring times steps are 14, 29, etc so resample and keep 15 minute intervals, and interpolate to fill in missing values
turbidity_spring = turbidity_spring.resample('1min').interpolate()
turbidity_spring = turbidity_spring.resample('15min').first()

## getting exceedance periods ## 

def get_exceedance_periods(df, turb_col, threshold, season_label):
    exceedances = df[turb_col] > threshold
    periods = []
    in_event = False
    for i in range(len(exceedances)):
        if exceedances.iloc[i] and not in_event:
            start = df.index[i]
            in_event = True
        elif not exceedances.iloc[i] and in_event:
            end = df.index[i]
            periods.append((season_label, start, end))
            in_event = False
    if in_event:
        periods.append((season_label, start, df.index[-1]))
    return periods

# get periods for spring and summer
spring_threshold = 9.33
summer_threshold = 5.35

spring_periods = get_exceedance_periods(turbidity_spring, 'Turbidity (NTU)', spring_threshold, 'spring')
summer_periods = get_exceedance_periods(turbidity_summer, 'Turbidity (FNU)', summer_threshold, 'summer')
# combine and export
all_periods = spring_periods + summer_periods
df_periods = pd.DataFrame(all_periods, columns=['season', 'start', 'end'])
sample_periods = df_periods.copy()

# export to CSV
df_periods.to_csv('turbidity_threshold_exceedance_periods.csv', index=False)

# calculate total exceedance time
df_periods['start'] = pd.to_datetime(df_periods['start'])
df_periods['end'] = pd.to_datetime(df_periods['end'])
# calculate duration for each row
df_periods['duration'] = df_periods['end'] - df_periods['start']
# group by season and sum durations
duration_by_season = df_periods.groupby('season')['duration'].sum()
# convert to minutes
duration_minutes = duration_by_season.apply(lambda x: x.total_seconds() / 60)
# print result
for season, minutes in duration_minutes.items():
    print(f"Total exceedance time in {season}: {minutes/60:.2f} hours")