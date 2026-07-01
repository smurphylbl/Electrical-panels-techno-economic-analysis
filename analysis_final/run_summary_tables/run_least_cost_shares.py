import os
import pandas as pd
from analysis_final import summary_funcs_final as sf
import set_version_control as svc
from analysis_final.run_summary_tables import define_input_vars_for_tables as div
import numpy as np
########################################################################################################################
# Directories
########################################################################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")


analysis_version_var = svc.analysis_version


########################################################################################################################
if "sensitivity" in analysis_version_var:
    lc_agg_var_list = div.sensitivity_agg_var_dict[analysis_version_var]
    lc_var_list = div.sensitivity_agg_var_dict[analysis_version_var]
else:
    lc_agg_var_list = div.least_cost_share_agg_var_list
    lc_var_list = div.least_cost_share_var_list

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

            #Least cost outcome
            least_cost_solution_file_name = f"least_cost_panel_outcome_by_case_{nec_version}_{ev_level}_{ochre_var}_for_analysis.parquet"
            least_cost_case_df = pd.read_parquet(os.path.join(INPUT_DATA_DIR,"least_cost_panel_outcomes",least_cost_solution_file_name))
            least_cost_case_df.reset_index(drop=False,inplace=True)
            least_cost_case_df.rename(columns={"build_existing_model.census_division":"census_division"}, inplace=True)

            #Adding some variables for aggregating stats
            least_cost_case_df["predicted_panel_amp_bin_simp"] = least_cost_case_df["predicted_panel_amp_bin"].replace(
                {"101-124": "101-199",
                 "125": "101-199",
                 "126-199": "101-199"})

            least_cost_case_df["kw_gap_bin"] = pd.cut(least_cost_case_df["capacity_gap_kw"],
                                                      bins=[-np.inf,0, 5, 10,15, 20, 25, np.inf],
                                                      labels=["<0","0-5","5-10","10-15","15-20","20-25","25+"])
     
            least_cost_case_df["has_replacement"] = least_cost_case_df["detailed_panel_outcome"].eq("replacement")
            least_cost_case_df["has_lpe"] = least_cost_case_df["case"].isin([6,7,13,14,16,17,18,19])
            least_cost_case_df["has_87"] = least_cost_case_df["nec_section"].eq(87)

    ########################################################################################################################
    ### Least-cost shares
    ########################################################################################################################
            for lc_var in lc_var_list:

                for agg_var_list in lc_agg_var_list:

                    #############################################################
                    # All buildings
                    #############################################################
                    
                    sf.calc_least_cost_shares_by_end_use(least_cost_case_df=least_cost_case_df,
                                                            lc_var=lc_var,
                                                            agg_var_list=agg_var_list,
                                                            nec_version=nec_version,
                                                            ev_level=ev_level,
                                                            ochre_var=ochre_var
                                                        )

                        
                    


