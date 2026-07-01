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



#Least-cost data 2023
least_cost_solution_file_name_2023 = f"least_cost_panel_outcome_by_case_nec_2023_{ev_level}_{ochre_var}_for_analysis.parquet"
least_cost_case_df_2023 = pd.read_parquet(os.path.join(INPUT_DATA_DIR,"least_cost_panel_outcomes",least_cost_solution_file_name_2023))


#Least-cost data 2026
least_cost_solution_file_name_2026 = f"least_cost_panel_outcome_by_case_nec_2026_{ev_level}_{ochre_var}_for_analysis.parquet"
least_cost_case_df_2026 = pd.read_parquet(os.path.join(INPUT_DATA_DIR,"least_cost_panel_outcomes",least_cost_solution_file_name_2026))

########################################################################################################################
#Function that compares NEC calculations between NEC versions
########################################################################################################################

sf.compare_nec_versions(lc_df_2023=least_cost_case_df_2023,
                  lc_df_2026=least_cost_case_df_2026,
                  filter_var="least_upfront_cost_case_mod_2",
                        nec_version=nec_version,
                        ev_level=ev_level,
                        ochre_status=ochre_var)

sf.compare_nec_versions(lc_df_2023=least_cost_case_df_2023,
                  lc_df_2026=least_cost_case_df_2026,
                  filter_var="least_lifecycle_cost_case_mod_2",
                        nec_version=nec_version,
                        ev_level=ev_level,
                        ochre_status=ochre_var
                        )