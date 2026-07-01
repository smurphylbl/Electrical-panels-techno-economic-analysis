import os
import pandas as pd
import config_version

########################################################################################################################
#Data and analysis versions
########################################################################################################################
data_input_version = config_version.data_input_version
data_processed_version = config_version.data_processed_version
analysis_version = config_version.data_analysis_version

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
LOOKUP_DIR = os.path.join(REPO_ROOT,"input_data","lookups")
########################################################################################################################
#Parameters associated with analysis version
########################################################################################################################

analysis_version_parameter_df = pd.read_excel(os.path.join(LOOKUP_DIR,"analysis_version_parameters.xlsx"),
                                              sheet_name=analysis_version)

### Model run parameters ###
nec_version_list = analysis_version_parameter_df["nec_version"].dropna().astype(int).astype(str).to_list()
nec_section_list = analysis_version_parameter_df["nec_section"].dropna().astype(int).astype(str).to_list()
ev_level_list = analysis_version_parameter_df["ev_level"].dropna().to_list()
ochre_list = analysis_version_parameter_df["ochre_status"].dropna().to_list()
case_list = analysis_version_parameter_df["cases"].dropna().to_list()

### Sensitivity analyses ###
sensitivity_breaker_space = analysis_version_parameter_df["sensitivity_breaker_space"].dropna().astype(bool).iloc[0]
sensitivity_cost_load_control = analysis_version_parameter_df["sensitivity_cost_load_control"].dropna().astype(bool).iloc[0]
sensitivity_cost_space_management = analysis_version_parameter_df["sensitivity_cost_space_mgmt"].dropna().astype(bool).iloc[0]
sensitivity_cost_panel_replacement = analysis_version_parameter_df["sensitivity_cost_panel_rplcmt"].dropna().astype(bool).iloc[0]
sensitivity_cost_smart_panel = analysis_version_parameter_df["sensitivity_cost_smart_panel"].dropna().astype(bool).iloc[0]
sensitivity_cost_lpe = analysis_version_parameter_df["sensitivity_cost_lpe"].dropna().astype(bool).iloc[0]

sensitivity_base_wh_screen = analysis_version_parameter_df["sensitivity_base_wh_screen"].dropna().astype(bool).iloc[0]
sensitivity_strict_wh_screen = analysis_version_parameter_df["sensitivity_strict_wh_screen"].dropna().astype(bool).iloc[0]
sensitivity_med_wh_screen = analysis_version_parameter_df["sensitivity_med_wh_screen"].dropna().astype(bool).iloc[0]

no_circuit_pause = analysis_version_parameter_df["no_circuit_pause"].dropna().astype(bool).iloc[0]

restrict_to_single_family = analysis_version_parameter_df["restrict_to_single_family"].dropna().astype(bool).iloc[0]




