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

analysis_version_var = svc.analysis_version

########################################################################################################################
#Inputs
########################################################################################################################
########################################################################################################################

base_var_list_list = div.bau_cost_delta_least_cost_var_list
agg_var_list_input_vars = div.lc_and_nec_savings_agg_var_list

nec_version_list = [f"nec_{nv}" for nv in svc.nec_version_list]
ev_level_list = svc.ev_level_list
ochre_screen_list = svc.ochre_list 



########################################################################################################################
#Running through calculations
########################################################################################################################
# for nec_version in nec_version_list:

for ev_level in ev_level_list:

    for oas in ochre_screen_list:
        ochre_var = "post_ochre" if oas == True else "pre_ochre"

      
        for base_var in base_var_list_list:

            for agg_var_list in agg_var_list_input_vars:


                sf.calculate_nec_savings_baseline_vs_least_cost_v2(lc_var=base_var,
                                                                agg_var_list=agg_var_list,
                                                                ev_level=ev_level,
                                                                   ochre_var=ochre_var)