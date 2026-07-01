import os
import pandas as pd
import set_version_control as svc
from analysis_final import summary_funcs_final as sf

#Input parameters
analysis_version_var = svc.analysis_version
nec_version = "nec_2023"
ev_level = "L2"
ochre_var = "post_ochre"

########################################################################
#Directories
########################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")

SUMMARY_TABLE_DIR =  os.path.join(REPO_ROOT,"summary_tables")
LOOKUP_DIR = os.path.join(INPUT_DATA_DIR,"lookups")
UPGRADE_DIR = os.path.join(INPUT_DATA_DIR,"combined_upgrades")
BASELINE_DIR = os.path.join(INPUT_DATA_DIR,"baseline")

########################################################################
#Loading data
######################################################################## 
least_cost_solution_file_name = f"least_cost_panel_outcome_by_case_{nec_version}_{ev_level}_{ochre_var}_for_analysis.parquet"
least_cost_case_df = pd.read_parquet(os.path.join(INPUT_DATA_DIR,"least_cost_panel_outcomes",least_cost_solution_file_name))
least_cost_case_df.reset_index(drop=False, inplace=True)

least_cost_case_df["dummy"] = 1


sf.compare_nec_sections(outcome_df=least_cost_case_df,
                                           filter_var="dummy",
                                           filter_val=1,
                                           agg_var_list=["dummy"],
                        nec_version=nec_version,
                        ev_level=ev_level,
                        ochre_status=ochre_var)

sf.compare_nec_sections(outcome_df=least_cost_case_df,
                                           filter_var="dummy",
                                           filter_val=1,
                                           agg_var_list=["dummy"],
                        nec_version=nec_version,
                        ev_level=ev_level,
                        ochre_status=ochre_var)