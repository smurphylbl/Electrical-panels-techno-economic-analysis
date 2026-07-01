import os
import pandas as pd
print("!!!",os.getcwd())
from analysis_final import summary_funcs_final as sf
import set_version_control as svc
from analysis_final.run_summary_tables import define_input_vars_for_tables as div
from collections import OrderedDict
analysis_version_var = svc.analysis_version


########################################################################################################################
#Directories
########################################################################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")

SUMMARY_TABLE_DIR =  os.path.join(REPO_ROOT,"summary_tables")
LOOKUP_DIR = os.path.join(INPUT_DATA_DIR,"lookups")
UPGRADE_DIR = os.path.join(INPUT_DATA_DIR,"combined_upgrades")
BASELINE_DIR = os.path.join(INPUT_DATA_DIR,"baseline")

########################################################################################################################
#Input data
########################################################################################################################
nec_version = "nec_2023"
ev_level = "L2"
ochre_var = "post_ochre"


least_cost_solution_file_name = f"least_cost_panel_outcome_by_case_{nec_version}_{ev_level}_{ochre_var}_for_analysis.parquet"
least_cost_case_df = pd.read_parquet(os.path.join(INPUT_DATA_DIR, "least_cost_panel_outcomes", least_cost_solution_file_name))
least_cost_case_df.reset_index(drop=False, inplace=True)


least_cost_case_df["load_total_post_upgrade_A"] = least_cost_case_df["load_total_post_upgrade_VA_220"] / 240


case_name_lookup = pd.read_csv(os.path.join(LOOKUP_DIR,"case_name_lookup.csv"))


baseline_df = pd.read_csv(os.path.join(BASELINE_DIR,"baseline_processed.csv"),
                          usecols=["building_id",
                                   "upgrade_costs.size_heating_system_primary_k_btu_h",
                                   "upgrade_costs.size_cooling_system_primary_k_btu_h"])
baseline_df.rename(columns={"upgrade_costs.size_cooling_system_primary_k_btu_h":"baseline.size_cooling_system_primary_k_btu_h",
                            "upgrade_costs.size_heating_system_primary_k_btu_h":"baseline.size_heating_system_primary_k_btu_h"},
                   inplace=True)


########################################################################################################################
#For solutions to BAU replacements, how much do each of the alternative technologies impact space and capacity
########################################################################################################################
upgrade_cols = ["case",
                "hp_backup_kw",
                "upgrade_costs.size_heating_system_primary_k_btu_h",
                "upgrade_costs.size_heat_pump_backup_primary_k_btu_h",
                "upgrade_costs.size_cooling_system_primary_k_btu_h"]

upgrade_df = pd.read_parquet(os.path.join(UPGRADE_DIR,"combined_upgrades_nec_2023_L2.parquet"),
                             columns=upgrade_cols)
upgrade_df.reset_index(drop=False,inplace=True)


#Baseline
baseline_mask = least_cost_case_df.loc[(least_cost_case_df["in_baseline_scenario"]==True)
                                    & (least_cost_case_df["bau_replaced"]==True)

                                    & ~(least_cost_case_df["detailed_panel_outcome"].isin(["replacement"]))].copy()

baseline_mask = baseline_mask.merge(upgrade_df,on=["building_id","case"],how="left")

########################################################################################################################
#Running calculations
########################################################################################################################
 
for least_cost_var in ["least_lifecycle_cost_case_mod_2","least_upfront_cost_case_mod_2"]:


    lc_mask = least_cost_case_df.loc[(least_cost_case_df["bau_replaced"]==True)
                                & (least_cost_case_df[least_cost_var]==True)
                                & ~(least_cost_case_df["detailed_panel_outcome"].isin(["replacement"]))].copy()

    lc_mask = lc_mask.merge(upgrade_df,on=["building_id","case"], how="left")

    
    ### Post-upgrade NEC calculations ###
    sf.compare_baseline_and_lc_by_var(baseline_df=baseline_mask.copy(),
                                lc_df=lc_mask,
                                comparison_var="load_total_post_upgrade_VA_220",
                                agg_var_list=["dummy"],
                                case_name_lookup=case_name_lookup,
                                nec_version=nec_version,
                                ev_level=ev_level,
                                ochre_var=ochre_var,
                                lc_var=least_cost_var)
    #
    sf.compare_baseline_and_lc_by_var(baseline_df=baseline_mask.copy(),
                                lc_df=lc_mask.copy(),
                                comparison_var="load_total_post_upgrade_A",
                                agg_var_list=["dummy"],
                                case_name_lookup=case_name_lookup,
                                nec_version=nec_version,
                                ev_level=ev_level,
                                ochre_var=ochre_var,
                                lc_var=least_cost_var)
    
    ### Breaker space gap ###
    sf.compare_baseline_and_lc_by_var(baseline_df=baseline_mask.copy(),
                                lc_df=lc_mask.copy(),
                                comparison_var="breaker_space_gap",
                                agg_var_list=["predicted_panel_amp_bin"],
                                case_name_lookup=case_name_lookup,
                                nec_version=nec_version,
                                ev_level=ev_level,
                                ochre_var=ochre_var,
                                lc_var=least_cost_var)
    #
    sf.compare_baseline_and_lc_by_var(baseline_df=baseline_mask.copy(),
                                lc_df=lc_mask.copy(),
                                comparison_var="breaker_space_gap",
                                agg_var_list=["dummy"],
                                case_name_lookup=case_name_lookup,
                                nec_version=nec_version,
                                ev_level=ev_level,
                                ochre_var=ochre_var,
                                lc_var=least_cost_var)

    ### HVAC cooling system size ###
    sf.compare_baseline_and_lc_by_var(baseline_df=baseline_mask.copy(),
                                lc_df=lc_mask.copy(),
                                comparison_var="upgrade_costs.size_cooling_system_primary_k_btu_h",
                                agg_var_list=["dummy"],
                                case_name_lookup=case_name_lookup,
                                nec_version=nec_version,
                                ev_level=ev_level,
                                ochre_var=ochre_var,
                                lc_var=least_cost_var)
    
    ### HVAC primary heating system size ###
    sf.compare_baseline_and_lc_by_var(baseline_df=baseline_mask.copy(),
                                lc_df=lc_mask.copy(),
                                comparison_var="upgrade_costs.size_heating_system_primary_k_btu_h",
                                agg_var_list=["dummy"],
                                case_name_lookup=case_name_lookup,
                                nec_version=nec_version,
                                ev_level=ev_level,
                                ochre_var=ochre_var,
                                lc_var=least_cost_var)

    ### HVAC backup heating system size ###
    sf.compare_baseline_and_lc_by_var(baseline_df=baseline_mask.copy(),
                                lc_df=lc_mask.copy(),
                                comparison_var="upgrade_costs.size_heat_pump_backup_primary_k_btu_h",
                                agg_var_list=["dummy"],
                                case_name_lookup=case_name_lookup,
                                nec_version=nec_version,
                                ev_level=ev_level,
                                ochre_var=ochre_var,
                                lc_var=least_cost_var)


