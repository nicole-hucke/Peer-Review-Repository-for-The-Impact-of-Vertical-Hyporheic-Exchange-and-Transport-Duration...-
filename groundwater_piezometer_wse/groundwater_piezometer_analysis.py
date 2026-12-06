import pandas as pd
import numpy as np
import os

directory = 'data'
WSE_dict = {}

for filename in os.listdir(directory): # iterate over all files in GW_and_Piezos folder
    if filename.endswith('.csv'): # checking if its a csv
        # construct the full file path
        file_path = os.path.join(directory, filename)
        df = pd.read_csv(file_path)
        df['Date_Time'] = pd.to_datetime(df['Date_Time'])
        # remove the '.csv' from the filename to use as the dictionary key
        key = filename[:-4]
        # store the data frame in the dictionary
        WSE_dict[key] = df

# for each piezometer, calculate h in each year
# h = groundwater WSE - piezometer WSE

h_results = {}
year_config = {
    2023: {
        "down": {
            "gw_left": "GW_down_left_2023",
            "gw_right": "GW_down_right_2023",
            "piezos": ["P1", "P2", "P3"],
            "piezo_suffix": "2023",
        },
        "up": {
            "gw_left": "GW_up_left_2023",
            "gw_right": "GW_up_right_2023",
            "piezos": ["P4", "P6"],
            "piezo_suffix": "2023",
        },
    },
}

for year, banks in year_config.items():
    for bank, cfg in banks.items():
        gw_left = WSE_dict[cfg["gw_left"]][["Date_Time"] + cfg["piezos"]].rename(
            columns={p: f"{p}_gw_left" for p in cfg["piezos"]}
        )
        gw_right = WSE_dict[cfg["gw_right"]][["Date_Time"] + cfg["piezos"]].rename(
            columns={p: f"{p}_gw_right" for p in cfg["piezos"]}
        )

        for piezo in cfg["piezos"]:
            piezo_key = f"{piezo}C_{cfg['piezo_suffix'][-2:]}_WSE"
            piezo_df = WSE_dict[piezo_key][["Date_Time", "WSE"]].rename(columns={"WSE": f"{piezo}_WSE"})

            merged = (
                piezo_df.merge(gw_left[["Date_Time", f"{piezo}_gw_left"]], on="Date_Time", how="inner")
                        .merge(gw_right[["Date_Time", f"{piezo}_gw_right"]], on="Date_Time", how="inner")
            )

            merged[f"{piezo}_h_left"] = merged[f"{piezo}_gw_left"] - merged[f"{piezo}_WSE"]
            merged[f"{piezo}_h_right"] = merged[f"{piezo}_gw_right"] - merged[f"{piezo}_WSE"]
            merged[f"{piezo}_h_average"] = merged[[f"{piezo}_h_left", f"{piezo}_h_right"]].mean(axis=1)

            h_results[f"{piezo}_{bank}_{year}"] = merged[[
                "Date_Time",
                f"{piezo}_WSE",
                f"{piezo}_gw_left",
                f"{piezo}_gw_right",
                f"{piezo}_h_left",
                f"{piezo}_h_right",
                f"{piezo}_h_average"
            ]]

# export data as csv files
output_dir = 'results'
for key, df in h_results.items():
    output_path = os.path.join(output_dir, f"{key}_hydraulic_head.csv")
    df.to_csv(output_path, index=False)

##### calculate seasonal averages ##### 
# only keep h averages for each piezometer: 
full_2023 = pd.DataFrame()
for key, df in h_results.items():
    if "2023" in key:
        piezo = key.split("_")[0]
        bank = key.split("_")[1]
        df_subset = df[["Date_Time", f"{piezo}_h_left", f"{piezo}_h_right", f"{piezo}_h_average"]]
        if full_2023.empty:
            full_2023 = df_subset
        else:
            full_2023 = full_2023.merge(df_subset, on="Date_Time", how="outer")

# separate 2023 data into seasons to calculate averages
spring_2023 = full_2023[(full_2023["Date_Time"] >= "2023-03-01") & (full_2023["Date_Time"] < "2023-06-19")]
summer_2023 = full_2023[(full_2023["Date_Time"] >= "2023-06-19") & (full_2023["Date_Time"] < "2023-09-21")]
# export as csv files
spring_2023.to_csv(os.path.join(output_dir, "spring_2023_hydraulic_head.csv"), index=False)
summer_2023.to_csv(os.path.join(output_dir, "summer_2023_hydraulic_head.csv"), index=False)

# spring min, max and average
spring_stats = spring_2023.describe().loc[["min", "max", "mean"]]
spring_stats.to_csv(os.path.join(output_dir, "spring_2023_summary.csv"))
# summer min, max and average
summer_stats = summer_2023.describe().loc[["min", "max", "mean"]]
summer_stats.to_csv(os.path.join(output_dir, "summer_2023_summary.csv"))