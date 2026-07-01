import os
import pandas as pd
from scipy.stats import percentileofscore

lookup_dir = "H:\Shared drives\Panel upgrade TEA\data\costs"

panel_cost_df = pd.read_csv(os.path.join(lookup_dir,"main_service_panel_costs_for_sampling.csv"))

percentile = percentileofscore(panel_cost_df["price_adjusted_USavg_2023USD"].values,10000, kind="rank")

print(99.9999999 - percentile)