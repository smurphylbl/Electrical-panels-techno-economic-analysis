import subprocess
import os

#Parameters that
version_var_list = ["final_analysis"]
data_input_version = "full_run_550k_20260508"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(SCRIPT_DIR)

ANALYSIS_DIR = os.path.join(REPO_ROOT,"paper_code","analysis_final")

for vv in version_var_list:
    #Updating the file that initializes version control

    with open(r"H:\My Drive\panels\panel_scripts\tea\final_pipeline\config_version.py","w") as f:
        f.write(f'data_input_version = "{data_input_version}"\n')
        f.write(f'data_processed_version = "{vv}"\n')
        f.write(f'data_analysis_version = "{vv}"\n')

    #################################################################################
    #Summary tables
    #################################################################################

    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_alt_tech_gap_impacts.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_capacity_space_management_tables.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_compare_nec_sections.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_compare_nec_versions.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_housing_stats.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_least_cost_shares.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_nec_cost_savings.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_panel_constraints.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_panel_outcomes.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_panel_cost_stats.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"run_summary_tables","run_solution_cat_shares.py")])

    #################################################################################
    # Plotting figures
    #################################################################################

    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"plot_results_final","plot_maps_final.py")])
    subprocess.run(["python", os.path.join(ANALYSIS_DIR,"plot_results_final","plot_panel_outcomes.py")])

