import os
import pandas as pd
from analysis_final import summary_funcs_final as sf
import set_version_control as svc
from analysis_final.run_summary_tables import define_input_vars_for_tables as div
########################################################################################################################
# Directories
########################################################################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")

SUMMARY_TABLE_DIR =  os.path.join(REPO_ROOT,"summary_tables")
LOOKUP_DIR = os.path.join(INPUT_DATA_DIR,"lookups")
UPGRADE_DIR = os.path.join(INPUT_DATA_DIR,"combined_upgrades")
BASELINE_DIR = os.path.join(INPUT_DATA_DIR,"baseline")

analysis_version_var = svc.analysis_version
 


########################################################################################################################
# Input files
########################################################################################################################

if "sensitivity" in analysis_version_var:
    base_var_list_list = div.sensitivity_base_var_list_for_list
    agg_var_list_input_vars = div.sensitivity_agg_var_dict[analysis_version_var]
else:
    base_var_list_list = div.capacity_space_management_base_var_list_list
    agg_var_list_input_vars = div.capacity_space_management_agg_var_list_input_vars


nec_version_list = [f"nec_{nv}" for nv in svc.nec_version_list]
ev_level_list = svc.ev_level_list 
ochre_screen_list = [True]
########################################################################################################################
#Running through calculations
########################################################################################################################
for nec_version in nec_version_list:

    for ev_level in ev_level_list:

        for oas in ochre_screen_list:
            ochre_var = "post_ochre" if oas == True else "pre_ochre"

            # # #Least cost outcome
            least_cost_solution_file_name = f"least_cost_panel_outcome_by_case_{nec_version}_{ev_level}_{ochre_var}_for_analysis.parquet"
            least_cost_case_df = pd.read_parquet(
                os.path.join(INPUT_DATA_DIR, "least_cost_panel_outcomes", least_cost_solution_file_name))
            least_cost_case_df.reset_index(drop=False, inplace=True)
            least_cost_case_df.rename(columns={"build_existing_model.census_division": "census_division"}, inplace=True)
            # # #Least cost controls
            least_cost_controls_file_name = f"least_cost_panel_management_controls_by_case_{nec_version}_{ev_level}_{ochre_var}_for_analysis.parquet"
            least_cost_control_df = pd.read_parquet(
                os.path.join(INPUT_DATA_DIR, "load_control_solutions", least_cost_controls_file_name))

            # #Panel management costs
            panel_management_solutions_file_name = f"least_cost_panel_management_costs_by_case_{nec_version}_{ev_level}_{ochre_var}_for_analysis.parquet"
            least_cost_panel_management_df = pd.read_parquet(
                os.path.join(INPUT_DATA_DIR, "panel_management_costs", panel_management_solutions_file_name),
                engine="pyarrow")

            for var_list in agg_var_list_input_vars:

                for base_var_list in base_var_list_list:
                    agg_var_input_list = base_var_list + var_list


                    ####################################################################################
                    # Share of least-cost solutions with panel management solution by loads under control
                    ####################################################################################
                    sf.get_load_control_shares_by_agg_var_list(load_control_df=least_cost_control_df,
                                                               agg_var_list=agg_var_input_list,
                                                               nec_version=nec_version,
                                                               ev_level=ev_level,
                                                               ochre_var=ochre_var)

                    # ####################################################################################
                    # # Number of loads under control in least-cost solutions with panel management solution
                    # ####################################################################################
                    sf.get_load_control_counts_by_agg_var_list(load_control_df=least_cost_control_df,
                                                               agg_var_list=agg_var_input_list,
                                                               nec_version=nec_version,
                                                               ev_level=ev_level,
                                                               ochre_var=ochre_var)
                    #
                    # ####################################################################################
                    # # Share of least-cost solutions by load control type (pause vs share)
                    # ####################################################################################
                    sf.get_load_control_type_shares_by_agg_var_list(load_control_df=least_cost_control_df,
                                                                    agg_var_list=agg_var_input_list,
                                                                    nec_version=nec_version,
                                                                    ev_level=ev_level,
                                                                    ochre_var=ochre_var)
                    ####################################################################################
                    # Share of least-cost solutions by space management
                    ####################################################################################
                    sf.get_least_cost_space_management_share_by_agg_var_list(
                        panel_management_cost_df=least_cost_panel_management_df,
                        agg_var_list=agg_var_input_list,
                        nec_version=nec_version,
                        ev_level=ev_level,
                        ochre_var=ochre_var)


                    ##########################################################################################
                    #Share of least-cost soutions by unique combinations of controlled loads
                    ###########################################################################################
                    sf.get_load_control_type_count_shares_by_agg_var_list(load_control_df=least_cost_control_df,
                                                                          agg_var_list=agg_var_input_list,
                                                                          nec_version=nec_version,
                                                                           ev_level=ev_level,
                                                                          ochre_var=ochre_var)
