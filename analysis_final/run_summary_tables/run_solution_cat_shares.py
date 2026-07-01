import os
import pandas as pd
from analysis_final import summary_funcs_final as sf
import set_version_control as svc


########################################################################################################################
# Directories
########################################################################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")

#Input parameters
analysis_version_var = svc.analysis_version
nec_version = "nec_2023"
ev_level = "L2"
ochre_var = "post_ochre"


########################################################################################################################
# Calculations
########################################################################################################################

least_cost_solution_file_name = f"least_cost_panel_outcome_by_case_{nec_version}_{ev_level}_{ochre_var}_for_analysis.parquet"
least_cost_case_df = pd.read_parquet(os.path.join(INPUT_DATA_DIR,"least_cost_panel_outcomes",least_cost_solution_file_name))
least_cost_case_df.reset_index(drop=False, inplace=True)


#Adding a dummy value for convenience in calculations
least_cost_case_df["dummy"] = 1


sf.lc_share_bau_panel_mgmt(outcome_df=least_cost_case_df,
                           lc_var="least_upfront_cost_case_mod_2",
                           nec_version=nec_version,
                           ev_level=ev_level,
                           ochre_status=ochre_var)
sf.lc_share_bau_panel_mgmt(outcome_df=least_cost_case_df,
                           lc_var="least_lifecycle_cost_case_mod_2",
                           nec_version=nec_version,
                           ev_level=ev_level,
                           ochre_status=ochre_var)