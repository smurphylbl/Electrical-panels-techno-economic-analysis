import os
import pandas as pd
import numpy as np
from analysis_final.plot_results_final import plot_funcs_final as pf
import set_version_control as svc

########################################################################################################################
# Directories
########################################################################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")

analysis_version_var = svc.analysis_version
SUMMARY_TABLE_DIR =  os.path.join(REPO_ROOT,"summary_tables",analysis_version_var)
FIGURE_DIR =  os.path.join(REPO_ROOT,"summary_tables",analysis_version_var)
 
summary_table_dir_2023 =  os.path.join(SUMMARY_TABLE_DIR,"nec_2023\L2\post_ochre")
summary_table_dir_2026 =  os.path.join(SUMMARY_TABLE_DIR,"nec_2026\L2\post_ochre")
 
########################################################################################################################
#Panel outcome by simplified panel bin, including national value
########################################################################################################################

#################################
#Reading in data
################################


#Panel bin
lc_outcome_by_panel_bin_df_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2023,
                                                            "panel_outcome",
                                                            "least_lifecycle_cost_case_mod_2",
                                                            "panel_outcome_by_least_lifecycle_cost_case_mod_2_predicted_panel_amp_bin_simp.csv"))
#National
lc_outcome_national_df_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2023,
                                                "panel_outcome",
                                                "least_lifecycle_cost_case_mod_2",
                                                  "panel_outcome_by_least_lifecycle_cost_case_mod_2.csv"))
# #Least-upfront cost outcome
upfront_outcome_by_panel_bin_df_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2023,
                                                    "panel_outcome",
                                                   "least_upfront_cost_case_mod_2",
                                                      "panel_outcome_by_least_upfront_cost_case_mod_2_predicted_panel_amp_bin_simp.csv"))

upfront_outcome_national_df_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2023,
                                                "panel_outcome",
                                                "least_upfront_cost_case_mod_2",
                                                  "panel_outcome_by_least_upfront_cost_case_mod_2.csv"))
# #Baseline outcome
#Panel bin
baseline_outcome_by_panel_bin_df = pd.read_csv(os.path.join(summary_table_dir_2023,
                                                        "panel_outcome",
                                                   "in_baseline_scenario",
                                                      "panel_outcome_by_in_baseline_scenario_predicted_panel_amp_bin_simp.csv"))

#National
baseline_outcome_national_df = pd.read_csv(os.path.join(summary_table_dir_2023,"panel_outcome","in_baseline_scenario","panel_outcome_by_in_baseline_scenario.csv"))
#




##################################################################
#Plotting - baseline vs least-cost upfront vs least-cost lifecycle
##################################################################

pf.plot_panel_outcome_for_paper_v3(baseline_panel_df=baseline_outcome_by_panel_bin_df,
                                  national_baseline_df=baseline_outcome_national_df,
                                   lc_upfront_panel_df=upfront_outcome_by_panel_bin_df_mod_2,
                                    national_upfront_df=upfront_outcome_national_df_mod_2,
                                   lc_lifecycle_panel_df=lc_outcome_by_panel_bin_df_mod_2,
                                   national_lifecycle_df=lc_outcome_national_df_mod_2,
                                   nec_version=2023,
                                   suffix_var="lc_mod_2")

########################################################################################################################
#Panel outcomes by least-cost and NEC version
########################################################################################################################

#2023
baseline_outcome_df_2023_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2023,"panel_outcome","in_baseline_scenario","panel_outcome_by_in_baseline_scenario.csv"))
upfront_outcome_df_2023_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2023,"panel_outcome","least_upfront_cost_case_mod_2","panel_outcome_by_least_upfront_cost_case_mod_2.csv"))
lifecycle_outcome_df_2023_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2023,"panel_outcome","least_lifecycle_cost_case_mod_2","panel_outcome_by_least_lifecycle_cost_case_mod_2.csv"))

# 2026
baseline_outcome_df_2026_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2026,"panel_outcome","in_baseline_scenario","panel_outcome_by_in_baseline_scenario.csv"))
upfront_outcome_df_2026_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2026,"panel_outcome","least_upfront_cost_case_mod_2","panel_outcome_by_least_upfront_cost_case_mod_2.csv"))
lifecycle_outcome_df_2026_mod_2 = pd.read_csv(os.path.join(summary_table_dir_2026,"panel_outcome","least_lifecycle_cost_case_mod_2","panel_outcome_by_least_lifecycle_cost_case_mod_2.csv"))

file_list_2023_mod_2 = [baseline_outcome_df_2023_mod_2, upfront_outcome_df_2023_mod_2, lifecycle_outcome_df_2023_mod_2]
file_list_2026_mod_2 = [baseline_outcome_df_2026_mod_2, upfront_outcome_df_2026_mod_2, lifecycle_outcome_df_2026_mod_2]

for df in file_list_2023_mod_2:
    df["nec_year"] = "2023"
for df in file_list_2026_mod_2:
    df["nec_year"] = "2026"

baseline_outcome_df_mod_2 = pd.concat([baseline_outcome_df_2023_mod_2, baseline_outcome_df_2026_mod_2])
baseline_outcome_df_mod_2["scenario"] = "in_baseline_scenario"

upfront_outcome_df_mod_2 = pd.concat([upfront_outcome_df_2023_mod_2, upfront_outcome_df_2026_mod_2])
upfront_outcome_df_mod_2["scenario"] = "least_upfront_cost_case_mod_2"

lifecycle_outcome_df_mod_2 = pd.concat([lifecycle_outcome_df_2023_mod_2, lifecycle_outcome_df_2026_mod_2])
lifecycle_outcome_df_mod_2["scenario"] = "least_lifecycle_cost_case_mod_2"

pf.plot_panel_outcome_by_nec_version(baseline_df=baseline_outcome_df_mod_2,
                                     upfront_df=upfront_outcome_df_mod_2,
                                     lifecycle_df=lifecycle_outcome_df_mod_2,
                                     suffix_var="lc_mod_2")

########################################################################################################################
#Least-cost solutions
########################################################################################################################

for nec_year in ["nec_2023","nec_2026"]:

    lc_solution_dir = os.path.join(SUMMARY_TABLE_DIR,f"{nec_year}\L2\post_ochre\least_cost_case_tech_shares")


    #No inefficient case
    lc_upfront_mod_2_solution_share_df = pd.read_csv(os.path.join(lc_solution_dir,"least_upfront_cost_case_mod_2","lc_solutions_by_least_upfront_cost_case_mod_2_by_bau_replaced_has_replacement.csv"))
    lc_lifecycle_mod_2_solution_share_df = pd.read_csv(os.path.join(lc_solution_dir,"least_lifecycle_cost_case_mod_2","lc_solutions_by_least_lifecycle_cost_case_mod_2_by_bau_replaced_has_replacement.csv"))


    pf.plot_least_cost_solution_shares(least_upfront_cost_solutions_df=lc_upfront_mod_2_solution_share_df,
                                    least_lifecycle_cost_solutions_df=lc_lifecycle_mod_2_solution_share_df,
                                    least_cost_suffix="mod_2",
                                    nec_year=nec_year)

############################################################################