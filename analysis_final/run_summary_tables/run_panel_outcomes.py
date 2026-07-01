import os
import pandas as pd
from analysis_final import summary_funcs_final as sf
import set_version_control as svc
from analysis_final.run_summary_tables import define_input_vars_for_tables as div
from collections import OrderedDict

########################################################################################################################
# Directories
########################################################################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")

analysis_version_var = svc.analysis_version
print("REPO ROOT!",REPO_ROOT)

# si.get_baseline_df_for_analysis()
########################################################################################################################
#Inputs
########################################################################################################################
########################################################################################################################
if "sensitivity" in analysis_version_var:
    base_var_list_list = div.sensitivity_base_var_list_for_list
    agg_var_list_input_vars = div.sensitivity_agg_var_dict[analysis_version_var]
else:

    base_var_list_list = div.panel_outcome_base_var_list_for_list
    agg_var_list_input_vars = div.panel_outcome_agg_var_list_input_vars

nec_version_list = [f"nec_{nv}" for nv in svc.nec_version_list] 
ev_level_list = svc.ev_level_list 
ochre_screen_list =  [True]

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
    
            least_cost_case_df.rename(columns={"build_existing_model.heating_fuel":"heating_fuel",
                                               "build_existing_model.state":"state"},inplace=True)
   
    
            least_cost_case_df["has_replacement"] = least_cost_case_df["detailed_panel_outcome"].eq("replacement")
            least_cost_case_df["predicted_panel_amp_bin_simp"] = least_cost_case_df["predicted_panel_amp_bin"].replace({"101-124": "101-199",
                                                                                                                         "125": "101-199",
                                                                                                                         "126-199": "101-199"})

            for var_list in agg_var_list_input_vars:

                for base_var_list in base_var_list_list:

                    agg_var_input_list = base_var_list + var_list
           
                    agg_var_input_list = list(OrderedDict.fromkeys(agg_var_input_list))

           
                    ####################################################################################
                    #Panel outcome (not simplified) - count-weighted
                    ####################################################################################
                    sf.get_panel_outcome_share_by_agg_var_list(least_cost_case_df=least_cost_case_df,
                                                               agg_var_list=agg_var_input_list,
                                                               nec_version=nec_version,
                                                               ev_level=ev_level,
                                                               ochre_var=ochre_var,
                                                               simplified=False,
                                                               energy_weighted=False)

      
                    ####################################################################################
                    # kW gap and panel bin gap
                    ####################################################################################
                    sf.get_kw_and_breaker_space_gap_by_agg_var_list(least_cost_case_df=least_cost_case_df,
                                                                    agg_var_list=agg_var_input_list,

                                                                    nec_version=nec_version,
                                                                    ev_level=ev_level,
                                                                    ochre_var=ochre_var,
                                                                    bau_replaced=False
                                                                    )
                
