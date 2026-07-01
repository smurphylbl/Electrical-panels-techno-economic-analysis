import plotly.graph_objects as go
import pandas as pd
import os
import set_version_control as svc
import plot_funcs_final as pf

analysis_version_var = svc.analysis_version
########################################################################
#Directories
########################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")

SUMMARY_TABLE_DIR = os.path.join(REPO_ROOT, "summary_tables", analysis_version_var)
FIGURE_DIR = os.path.join(REPO_ROOT, "summary_tables", analysis_version_var)

SUMMARY_TABLE_DIR_2023 = os.path.join(SUMMARY_TABLE_DIR, "nec_2023\L2\post_ochre")
SUMMARY_TABLE_DIR_2026 = os.path.join(SUMMARY_TABLE_DIR, "nec_2026\L2\post_ochre")

#Types of constraints
constraint_type_df = pd.read_csv(os.path.join(SUMMARY_TABLE_DIR_2023,"constraint_type\in_baseline_scenario","constraint_type_by_in_baseline_scenario_state.csv"))
constraint_type_df["any_capacity"] = constraint_type_df[["capacity_and_space","capacity_only"]].sum(axis=1)
constraint_type_df["any_space"] = constraint_type_df[["capacity_and_space","space_only"]].sum(axis=1)
constraint_type_df["any_constraint"] = constraint_type_df[["capacity_and_space","space_only","capacity_only"]].sum(axis=1)

constraint_type_mask = constraint_type_df.loc[
                                             
                                               (constraint_type_df["in_baseline_scenario"]==True)
                                               ]


#Panel outcomes
lc_lifecycle_panel_outcome_df = pd.read_csv(os.path.join(SUMMARY_TABLE_DIR_2023,"panel_outcome\least_lifecycle_cost_case_mod_2","panel_outcome_by_least_lifecycle_cost_case_mod_2_state.csv"))
lc_lifecycle_panel_outcome_mask = lc_lifecycle_panel_outcome_df.loc[
                                         (lc_lifecycle_panel_outcome_df["least_lifecycle_cost_case_mod_2"]==True)
                                ].copy()

lc_upfront_panel_outcome_df = pd.read_csv(os.path.join(SUMMARY_TABLE_DIR_2023,"panel_outcome\least_upfront_cost_case_mod_2","panel_outcome_by_least_upfront_cost_case_mod_2_state.csv"))
lc_upfront_panel_outcome_mask = lc_upfront_panel_outcome_df.loc[
                                         (lc_upfront_panel_outcome_df["least_upfront_cost_case_mod_2"]==True)
                                ].copy()

########################################################################################################################
#Constraint maps
########################################################################################################################
constraint_space_input_list = [constraint_type_mask,"any_space",""]
constraint_capacity_input_list = [constraint_type_mask,"any_capacity",""]
constraint_any_input_list = [constraint_type_mask,"any_constraint",""]

# Space
pf.plot_state_map(input_df=constraint_space_input_list[0],
               plot_var=constraint_space_input_list[1],
               title=constraint_space_input_list[2],
               input_file_name="constraint_type_by_case_nec_section_state")

#Capacity
pf.plot_state_map(input_df=constraint_capacity_input_list[0],
               plot_var=constraint_capacity_input_list[1],
               title=constraint_capacity_input_list[2],
               input_file_name="constraint_type_by_case_nec_section_state")

#Any constraint
pf.plot_state_map(input_df=constraint_any_input_list[0],
               plot_var=constraint_any_input_list[1],
               title=constraint_any_input_list[2],
               input_file_name="constraint_type_by_case_nec_section_state")

########################################################################################################################
#Least-cost
########################################################################################################################

pf.plot_state_map(input_df=lc_lifecycle_panel_outcome_mask,
               plot_var="replacement",
               title="Share of buildings with panel replacement under least-cost strategies",
               input_file_name="replacement_least_lifecycle_cost_mod_2_by_state")

pf.plot_state_map(input_df=lc_upfront_panel_outcome_mask,
               plot_var="replacement",
               title="Share of buildings with panel replacement under least-cost strategies",
               input_file_name="replacement_least_upfront_cost_mod_2_by_state")

