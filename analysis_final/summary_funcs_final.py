import os
import pandas as pd
import numpy as np
import set_version_control as svc

from itertools import chain

########################################################################
#Directories
########################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")

LOOKUP_DIR = os.path.join(INPUT_DATA_DIR,"lookups")
UPGRADE_DIR = os.path.join(INPUT_DATA_DIR,"combined_upgrades")
BASELINE_DIR = os.path.join(INPUT_DATA_DIR,"baseline")

analysis_version_var = svc.analysis_version
SUMMARY_TABLE_DIR =  os.path.join(REPO_ROOT,"summary_tables",analysis_version_var)

###############################################################################################################################
#Functions used in run_panel_outcomes
###############################################################################################################################

def get_panel_outcome_share_by_agg_var_list(least_cost_case_df, agg_var_list, nec_version, ev_level, ochre_var, simplified,energy_weighted):

    ###############################################################
    if simplified == True:
        panel_outcome_var = "detailed_panel_outcome_simp"

    else:
        panel_outcome_var = f"detailed_panel_outcome"  # _{nec_section}"
    ###############################################################

    ##################################################################
    #Calculating shares
    ##################################################################
    energy_var = "report_simulation_output.energy_use_total_m_btu"
    if energy_weighted == True:
        panel_outcome_by_case_share = pd.pivot_table(data=least_cost_case_df,
                                                     index=agg_var_list,
                                                     columns=panel_outcome_var,
                                                     values=energy_var,
                                                     aggfunc="sum")
    else:

        panel_outcome_by_case_share = pd.pivot_table(data=least_cost_case_df,
                                                     index=agg_var_list,
                                                     columns=panel_outcome_var,
                                                     values="building_id",
                                                     aggfunc="count")

    panel_outcome_by_case_share["total"] = panel_outcome_by_case_share.sum(axis=1)
    panel_outcome_cols = least_cost_case_df[panel_outcome_var].unique()
    for p in panel_outcome_cols:
        panel_outcome_by_case_share[p] = panel_outcome_by_case_share[p] / panel_outcome_by_case_share["total"]


    nec_section_var = [x for x in agg_var_list if "nec_section" == x]
    suffix_var_list = [x for x in agg_var_list if
                       x not in ["nec_version", "nec_section", "ev_level"]]  # + [nec_section_var]

    ##########################
    # File name
    ##########################
    suffix_var = "_".join(agg_var_list)
    file_name_suffix_list = []
    if simplified == True:
        # file_name_suffix_list.append("_simp")
        base_file_name_simplified_suffix = "_simp"
    else:
        base_file_name_simplified_suffix = ""
    if energy_weighted == True:
        # file_name_suffix_list.append("_energy_weighted")
        base_file_name_energy_weighted_suffix = "_ew"
    else:
        base_file_name_energy_weighted_suffix = ""


    base_var = agg_var_list[0]
    base_file_name = f"panel_outcome{base_file_name_simplified_suffix}{base_file_name_energy_weighted_suffix}"
    output_dir = os.path.join(SUMMARY_TABLE_DIR, nec_version, ev_level,
                              ochre_var, base_file_name, base_var)
    os.makedirs(output_dir, exist_ok=True)

    panel_outcome_by_case_share.to_csv(os.path.join(output_dir, f"{base_file_name}_by_{suffix_var}.csv"))

def get_kw_and_breaker_space_gap_by_agg_var_list(least_cost_case_df,agg_var_list,nec_version,ev_level,ochre_var,bau_replaced):

    ##################################################
    #identifying BAU replacements
    #################################################

    if bau_replaced == True:
        bau_mask  = least_cost_case_df.loc[(least_cost_case_df["case"] == 2)
                                   & (least_cost_case_df["nec_section"].isin([83,"83"]))
                                   & (least_cost_case_df["nec_version"].isin(["nec_2023",2023]))
                                   & (least_cost_case_df["detaddiled_panel_outcome"]=="replacement") ].copy()
        bau_mask["bau_replaced"] = True
 
        bau_vars = ["building_id","ev_level","bau_replaced"]
        merge_vars = ["building_id","ev_level"]
        least_cost_case_df = least_cost_case_df.merge(bau_mask[bau_vars],on=merge_vars,how="left")

        least_cost_case_mask = least_cost_case_df.loc[least_cost_case_df["bau_replaced"]==True].copy()
    else:
        least_cost_case_mask = least_cost_case_df



    gap_vars = ["capacity_gap_kw","capacity_gap_amp","breaker_space_gap","load_total_pre_upgrade_VA_220","load_total_post_upgrade_VA_220"]
    gaps_by_agg_var_list = least_cost_case_mask.groupby(by=agg_var_list)[gap_vars].aggregate(["mean","median","count"])

    ####################################################
    #Outputting results
    ####################################################
    suffix_var = "_".join(agg_var_list)
    base_var = agg_var_list[0]
    output_dir = os.path.join(SUMMARY_TABLE_DIR,
                              nec_version,
                              ev_level,
                              ochre_var,
                              "kw_and_space_gap",
                              base_var)
    os.makedirs(output_dir, exist_ok=True)
    bau_replaced_var = "bau_replaced" if bau_replaced==True else ""
    gaps_by_agg_var_list.to_csv(os.path.join(output_dir,
                                                     f"gaps_by_{suffix_var}_{bau_replaced_var}.csv"))

###############################################################################################################################
#Functions used in run_least_cost_shares
###############################################################################################################################

def calc_least_cost_shares_by_end_use(least_cost_case_df,
                                      lc_var,
                                      agg_var_list,
                                      nec_version,
                                      ev_level,
                                      ochre_var):

    ########################################################################
    #Calculating shares by the different installed technologies
    ########################################################################
    #Reading in map of case to technologies
    case_tech_df = pd.read_excel(os.path.join(LOOKUP_DIR,"alt_tech_to_case_map.xlsx"),
                                 sheet_name="name_map",
                                 keep_default_na=False,
                                 na_values=["NA","",np.nan])

    #Down-selecting data
    lc_cols = ["building_id","case",lc_var] + agg_var_list + ["nec_section", "detailed_panel_outcome"]
    mask = least_cost_case_df.loc[(least_cost_case_df[lc_var] == True),lc_cols].copy()


    #Adding the technology types
    mask = mask.merge(case_tech_df,on="case",how="left")
  
    #Bringing the technology categories down into a single column
    tech_cols = [x for x in case_tech_df.columns if x not in ["case"]]
    melt_df = pd.melt(mask,
                      id_vars=lc_cols,
                      value_vars=tech_cols,
                      value_name="var",
                      var_name="cat")
  
    #Calculating the share of solutions with each type of end use
    melt_df["dummy"] = 1
    groupby_vars = agg_var_list + ["cat","var"]
    tech_agg_df = melt_df.groupby(by=groupby_vars,as_index=False)["dummy"].sum()

    #Calculate the share across each end use

    tech_agg_df["total"] = tech_agg_df.groupby(by=groupby_vars[0:-1])["dummy"].transform("sum")

    tech_agg_df["share"] = tech_agg_df["dummy"] / tech_agg_df["total"]

    ####################################################################################################################
    # Share of least-cost solutions by NEC section
    ####################################################################################################################

    ####################################################################################################################
    # Share of least-cost solutions by panel outcome
    ####################################################################################################################
    panel_outcome_shares = get_share_by_list(input_df=mask,
                                             solution_type_var="detailed_panel_outcome",
                                             agg_var_list=agg_var_list)

    ####################################################################################################################
    # Share of least-cost solutions by nec section
    ####################################################################################################################
    nec_section_shares = get_share_by_list(input_df=mask,
                                             solution_type_var="nec_section",
                                             agg_var_list=agg_var_list)
  
    nec_section_shares["var"].replace({83:"NEC 220.83",
                                       87:"NEC 220.87"}, inplace=True)
    ####################################################################################################################
    # Combining results
    ####################################################################################################################
    lc_solution_df = pd.concat([tech_agg_df,
                                nec_section_shares,
                                panel_outcome_shares
                                ])
    ####################################################################################################################
    # Outputting
    ####################################################################################################################
    suffix_var = "_".join(agg_var_list)
    output_dir = os.path.join(SUMMARY_TABLE_DIR, nec_version, ev_level,
                              ochre_var, "least_cost_case_tech_shares", lc_var)
    os.makedirs(output_dir, exist_ok=True)

    lc_solution_df.to_csv(os.path.join(output_dir, f"lc_solutions_by_{lc_var}_by_{suffix_var}.csv"))
   
def get_share_by_list(input_df,solution_type_var,agg_var_list):
   
    input_df["dummy"] = 1
    group_vars = agg_var_list + [solution_type_var]
    least_cost_count_by_vars = input_df.groupby(by=group_vars, as_index=False)["dummy"].sum()
    least_cost_count_by_vars["total"] = least_cost_count_by_vars.groupby(by=agg_var_list)["dummy"].transform("sum").values
    least_cost_count_by_vars["share"] = least_cost_count_by_vars["dummy"] / least_cost_count_by_vars["total"]

    least_cost_count_by_vars["cat"] = solution_type_var
    least_cost_count_by_vars.rename(columns={solution_type_var:"var"},inplace=True)
    return least_cost_count_by_vars

###############################################################################################################################
#Functions used in run_nec_cost_savings
###############################################################################################################################

def calculate_nec_savings_baseline_vs_least_cost_v2(lc_var, agg_var_list, ev_level, ochre_var):

    '''Function calculates the cost savings between the baseline scenario, 2023 NEC least-cost outcomes,
     and 2026 least-cost outcomes' for homes that '''
    ###############################################################################
    #Sample weight
    ###############################################################################
    baseline_df = pd.read_csv(os.path.join(BASELINE_DIR, "baseline_processed.csv"))
    sample_weight = baseline_df["build_existing_model.sample_weight"].unique()[0]

    ###############################################################################
    #Loading least-cost files
    ###############################################################################
    lc_dir = os.path.join(INPUT_DATA_DIR,"least_cost_panel_outcomes")
    base_file_name_2023 = f"least_cost_panel_outcome_by_case_nec_2023_{ev_level}_post_ochre_for_analysis.parquet"
    base_file_name_2026 = f"least_cost_panel_outcome_by_case_nec_2026_{ev_level}_post_ochre_for_analysis.parquet"

    least_cost_df_2023 = pd.read_parquet(os.path.join(lc_dir,base_file_name_2023))
    least_cost_df_2026 = pd.read_parquet(os.path.join(lc_dir, base_file_name_2026))

    least_cost_df_2023.reset_index(drop=False,inplace=True)
    least_cost_df_2026.reset_index(drop=False,inplace=True)

    ####################################################################################################################
    ### Identifying panel replacements in the baseline scenario ###
    ####################################################################################################################

    baseline_mask_2023 = least_cost_df_2023.loc[(least_cost_df_2023["in_baseline_scenario"] == True)
                                & (least_cost_df_2023["bau_replaced"]==True)].copy()

    baseline_mask_2026 = least_cost_df_2026.loc[(least_cost_df_2026["in_baseline_scenario"] == True)
                                           & (least_cost_df_2026["bau_replaced"] == True)].copy()

    #Making sure baseline cost includes panel replacement if there is a panel replacement
    baseline_mask_2023["lifecycle_cost"] = baseline_mask_2023["lifecycle_cost_default_panel_no_mgmt"]
    baseline_mask_2023["upfront_cost"] = baseline_mask_2023["upfront_cost_default_panel_no_mgmt"]
    baseline_mask_2023["panel_outcome_cost"] = baseline_mask_2023["panel_outcome_cost_default_panel_no_mgmt"]
    baseline_mask_2023["solution_type"] = "bau"

    baseline_mask_2026["lifecycle_cost"] = baseline_mask_2026["lifecycle_cost_default_panel_no_mgmt"]
    baseline_mask_2026["upfront_cost"] = baseline_mask_2026["upfront_cost_default_panel_no_mgmt"]
    baseline_mask_2026["panel_outcome_cost"] = baseline_mask_2026["panel_outcome_cost_default_panel_no_mgmt"]
    baseline_mask_2026["solution_type"] = "bau"

    ####################################################################################################################
    ###Down-selectin to least-cost solutions ###
    ####################################################################################################################

    least_cost_mask_2023 = least_cost_df_2023.loc[(least_cost_df_2023[lc_var] == True)].copy()
    least_cost_mask_2026 = least_cost_df_2026.loc[(least_cost_df_2026[lc_var] == True)].copy()


    least_cost_mask_2023["solution_type"] = lc_var
    least_cost_mask_2026["solution_type"] = lc_var

    #Tracking which LC-solutions have replacements
    least_cost_mask_2023["lc_has_replacement"] = least_cost_mask_2023["detailed_panel_outcome"].eq("replacement")
    least_cost_mask_2026["lc_has_replacement"] = least_cost_mask_2026["detailed_panel_outcome"].eq("replacement")

    #Adding these flags to the baseline data
    merge_cols  = ["building_id","lc_has_replacement"]

    baseline_mask_2023 = baseline_mask_2023.merge(least_cost_mask_2023[merge_cols], on="building_id", how="left")
    baseline_mask_2026 = baseline_mask_2026.merge(least_cost_mask_2026[merge_cols],on="building_id",how="left")
    ####################################################################################################################
    ###Adding a variable to confirm that confirm there is a cost for each scenario
    ####################################################################################################################

    combined_mask_df = pd.concat([baseline_mask_2023,
                                  baseline_mask_2026,
                                  least_cost_mask_2023,
                                  least_cost_mask_2026,
                                  ])

    data_completion_pivot = combined_mask_df.pivot_table(index=["nec_version","building_id"],
                                                     columns="solution_type",
                                                     values="lifecycle_cost",
                                                     aggfunc="count").reset_index()

    data_completion_pivot["complete_data"] = data_completion_pivot[["bau",lc_var]].sum(axis=1).eq(2)


    combined_mask_df = combined_mask_df.merge(data_completion_pivot[["building_id","complete_data","nec_version"]],on=["nec_version","building_id"],how="left")

    complete_data_mask = combined_mask_df.loc[(combined_mask_df["complete_data"]==True)].copy()



    ####################################################################################################################
    ###Aggregating costs ###
    ####################################################################################################################

    least_cost_var_list = ["lifecycle_cost",
                           "upfront_cost",
                           "fuel_cost_npv",
                           "panel_outcome_cost",
                           # "panel_replacement_cost",
                           "upgrade_costs.upgrade_cost_usd"]

    melt_index_vars = agg_var_list + ["nec_version","solution_type","building_id"]
    cost_comparison_df = complete_data_mask.melt(id_vars=melt_index_vars,
                                               value_vars=least_cost_var_list,
                                               var_name="cost_type",
                                               value_name="cost"
                                               )
    pivot_index_vars = agg_var_list + ["cost_type"]
    cost_comparison_pivot_df = cost_comparison_df.pivot_table(index=pivot_index_vars,
                                                              columns=["nec_version","solution_type"],
                                                              values="cost",
                                                              aggfunc="sum")

    building_count = cost_comparison_df.pivot_table(index=pivot_index_vars,
                                                    columns=["nec_version","solution_type"],
                                                    values="building_id",
                                                    aggfunc="count")


    ####################################################################################################################
    ###Calculating savings ###
    ####################################################################################################################
    cost_comparison_pivot_df["least_cost_savings_2023"] = cost_comparison_pivot_df[(2023,"bau")] - cost_comparison_pivot_df[(2023,lc_var)]
    cost_comparison_pivot_df["least_cost_savings_2026"] = cost_comparison_pivot_df[(2026, "bau")] - cost_comparison_pivot_df[(2026, lc_var)]
    cost_comparison_pivot_df["nec_savings_lc"] = cost_comparison_pivot_df[(2023,lc_var)] - cost_comparison_pivot_df[(2026,lc_var)]
    cost_comparison_pivot_df["nec_savings_bau"] = cost_comparison_pivot_df[(2023, "bau")] - cost_comparison_pivot_df[ (2026, "bau")]
    cost_comparison_pivot_df["nec_and_lc_savings"] = cost_comparison_pivot_df[(2023, "bau")] - cost_comparison_pivot_df[ (2026, lc_var)]
    # cost_comparison_pivot_df["nec_savin_bau_own_replacement"] = cost_comparison_pivot_df[(2023, "bau")] - cost_comparison_pivot_df[ ("2026 alt", "bau")]
    cost_comparison_pivot_df = cost_comparison_pivot_df * sample_weight

    cost_comparison_pivot_df["building_count_2023_bau"] = building_count[(2023, "bau")]
    cost_comparison_pivot_df["building_count_2023_lc"] = building_count[(2023, lc_var)]
    cost_comparison_pivot_df["building_count_2026_bau"] = building_count[(2026, "bau")]
    cost_comparison_pivot_df["building_count_2026_lc"] = building_count[(2026, lc_var)]

    cost_comparison_pivot_df["building_count_2023_scaled"] = cost_comparison_pivot_df["building_count_2023_lc"]* sample_weight

    ####################################################################################################################
    ###Calculating savings ###
    ####################################################################################################################
    output_dir = os.path.join(SUMMARY_TABLE_DIR,"nec_and_lc_cost_delta")
    os.makedirs(output_dir,exist_ok=True)

    suffix_var = "_".join(pivot_index_vars)
    file_name = f"nec_and_lc_cost_delta_vs_baseline_by_{lc_var}_{suffix_var}_{ev_level}_{ochre_var}.csv"
    cost_comparison_pivot_df.to_csv(os.path.join(output_dir, file_name))


###############################################################################################################################
#Functions used in run_panel_constraints
###############################################################################################################################

def get_constraint_by_agg_var_list(panel_screen_df, agg_var_list, nec_version, ev_level, ochre_var):
    panel_screen_df["dummy"] = 1
    constraint_var = f"constraint_type"

    constraint_type_by_case = panel_screen_df.pivot_table(index=agg_var_list,
                                                          columns=constraint_var,
                                                          values="dummy",
                                                          aggfunc="sum")
    constraint_type_list = constraint_type_by_case.columns
    constraint_type_by_case["total"] = constraint_type_by_case.sum(axis=1)

    for c in constraint_type_list:
        constraint_type_by_case[c] = constraint_type_by_case[c] / constraint_type_by_case["total"]

    suffix_var = "_".join(agg_var_list)
    base_var = agg_var_list[0]
    output_dir = os.path.join(SUMMARY_TABLE_DIR,
                              nec_version,
                              ev_level,
                              ochre_var,
                              "constraint_type",
                              base_var)
    os.makedirs(output_dir, exist_ok=True)
    constraint_type_by_case.to_csv(os.path.join(output_dir,
                                                f"{constraint_var}_by_{suffix_var}.csv"))

    return constraint_type_by_case

###############################################################################################################################
#Functions used in run_capacity_space_management_tables
###############################################################################################################################

def get_load_control_shares_by_agg_var_list(load_control_df, agg_var_list, nec_version, ev_level, ochre_var):

    solution_mask = load_control_df.loc[(load_control_df["panel_management_solution"] == True)
                                        & (~load_control_df["solution_id"].isin([7777, "7777"]))
                                        & (load_control_df["detailed_panel_outcome"].isin(["capacity_management_only",
                                                                                           "capacity_and_space_management"]))
                                        ].copy()

    id_var_list = agg_var_list + ["building_id", "solution_id"]
    control_melt_df = solution_mask.melt(id_vars=id_var_list,
                                         value_vars=["circuit_pause_id",
                                                     "secondary_cs_load_id"],
                                         value_name="controlled_load_id",
                                         var_name="control_type")

    control_melt_df.dropna(subset=["controlled_load_id"], inplace=True)
    control_melt_df.sort_values(by=["building_id", "solution_id"], ascending=True, inplace=True)

    #####################################################################
    # Share of buildings that have a given load in a load control solution
    #####################################################################
    share_by_load_case = control_melt_df.pivot_table(index=agg_var_list,
                                                     columns="controlled_load_id",
                                                     values="building_id",
                                                     aggfunc="count")

    controlled_building_count = control_melt_df.groupby(by=agg_var_list)["building_id"].nunique().to_frame()

    controlled_building_count.rename(columns={"building_id": "total_buildings"}, inplace=True)

    share_by_load_case = share_by_load_case.join(controlled_building_count)

    # share_by_load_case["total_buildings"] = controlled_building_count.values
    load_cols = [x for x in share_by_load_case.columns if x != "total_buildings"]
    for c in load_cols:
        share_by_load_case[c] = share_by_load_case[c] / share_by_load_case["total_buildings"]

    # Adding load names

    load_names = get_load_cols()
    load_ids = [x for x in range(0, len(load_names))]
    load_id_name_dict = {k: v for k, v in zip(load_ids, load_names)}

    share_by_load_case.rename(columns=load_id_name_dict, inplace=True)

    suffix_var = "_".join(agg_var_list)
    base_var = agg_var_list[0]
    output_dir = os.path.join(SUMMARY_TABLE_DIR,
                              nec_version,
                              ev_level,
                              ochre_var,
                              "controlled_loads",
                              base_var)
    os.makedirs(output_dir, exist_ok=True)
    share_by_load_case.to_csv(os.path.join(os.path.join(output_dir,
                                                        f"controlled_loads_by_{suffix_var}.csv")))

def get_load_control_counts_by_agg_var_list(load_control_df, agg_var_list, nec_version, ev_level, ochre_var):
    solution_mask = load_control_df.loc[(load_control_df["panel_management_solution"] == True)
                                        & (~load_control_df["solution_id"].isin([7777, "7777"]))
                                        & (load_control_df["detailed_panel_outcome"].isin(["capacity_management_only",
                                                                                           "capacity_and_space_management"]))
                                        ].copy()

    id_var_list = agg_var_list + ["building_id", "solution_id"]
    control_melt_df = solution_mask.melt(id_vars=id_var_list,
                                         value_vars=["circuit_pause_id",
                                                     "secondary_cs_load_id"],
                                         value_name="controlled_load_id",
                                         var_name="control_type")

    control_melt_df.dropna(subset=["controlled_load_id"], inplace=True)
    control_melt_df.sort_values(by=["building_id", "solution_id"], ascending=True, inplace=True)


    #####################################################################
    # Share of buildings that have a given number of load in a load control solution
    #####################################################################
    group_var_list = agg_var_list + ["building_id"]
    controlled_load_count_by_building = control_melt_df.groupby(by=group_var_list, as_index=False)[
        "controlled_load_id"].count()
    controlled_load_count_by_building.rename(columns={"controlled_load_id": "controlled_load_count"}, inplace=True)

    controlled_count_agg = controlled_load_count_by_building.pivot_table(index=agg_var_list,
                                                                         columns="controlled_load_count",
                                                                         values="building_id",
                                                                         aggfunc="count")

 
    # Building count
    controlled_building_count = control_melt_df.groupby(by=agg_var_list)["building_id"].nunique().to_frame()
    controlled_building_count.rename(columns={"building_id": "total_buildings"}, inplace=True)

    controlled_count_agg = controlled_count_agg.join(controlled_building_count)

    count_cols = [x for x in controlled_count_agg.columns if x != "total_buildings"]
    for c in count_cols:
        controlled_count_agg[c] = controlled_count_agg[c] / controlled_count_agg["total_buildings"]

    # Adding load names
    load_names = get_load_cols()
    load_ids = [x for x in range(0, len(load_names))]
    load_id_name_dict = {k: v for k, v in zip(load_ids, load_names)}

    controlled_building_count.rename(columns=load_id_name_dict, inplace=True)

    suffix_var = "_".join(agg_var_list)

    base_var = agg_var_list[0]
    output_dir = os.path.join(SUMMARY_TABLE_DIR,
                              nec_version,
                              ev_level,
                              ochre_var,
                              "controlled_load_count",
                              base_var)
    os.makedirs(output_dir, exist_ok=True)
    controlled_count_agg.to_csv(os.path.join(os.path.join(output_dir,
                                                          f"controlled_load_count_by_{suffix_var}.csv")))

def get_load_control_type_shares_by_agg_var_list(load_control_df, agg_var_list, nec_version, ev_level, ochre_var):
    # Subetting to least-cost solution across cases that have a panel management solution
    solution_mask = load_control_df.loc[(load_control_df["panel_management_solution"] == True)
                                        & (~load_control_df["solution_id"].isin([7777, "7777"]))
                                        & (load_control_df["detailed_panel_outcome"].isin(["capacity_management_only",
                                                                                           "capacity_and_space_management"]))
                                        ]

    group_var_list = agg_var_list + ["building_id", "solution_id"]
    load_control_type_count_df = solution_mask.groupby(by=group_var_list,
                                                       as_index=False,
                                                       observed=True)[["circuit_pause",
                                                                       "circuit_share"]].sum()

    load_control_type_count_df["control_type"] = np.vectorize(assign_control_type)(
        load_control_type_count_df["circuit_pause"],
        load_control_type_count_df["circuit_share"])


    control_type_share_by_case = load_control_type_count_df.pivot_table(index=agg_var_list,
                                                                        columns="control_type",
                                                                        values="building_id",
                                                                        aggfunc="count")

    control_type_share_by_case["total"] = control_type_share_by_case.sum(axis=1)
    control_cols = [x for x in control_type_share_by_case.columns if "total" not in x]
    for c in control_cols:
        control_type_share_by_case[c] = control_type_share_by_case[c] / control_type_share_by_case["total"]


    suffix_var = "_".join(agg_var_list)
    base_var = agg_var_list[0]  # case or least-cost var
    output_dir = os.path.join(SUMMARY_TABLE_DIR,
                              nec_version,
                              ev_level,
                              ochre_var,
                              "control_type",
                              base_var)
    os.makedirs(output_dir, exist_ok=True)
    control_type_share_by_case.to_csv(os.path.join(output_dir,
                                                   f"control_type_by_{suffix_var}.csv"))

    return control_type_share_by_case

def get_least_cost_space_management_share_by_agg_var_list(panel_management_cost_df, agg_var_list, nec_version, ev_level,
                                                          ochre_var):

    mask = panel_management_cost_df.loc[panel_management_cost_df["detailed_panel_outcome"].isin(["space_management_only",
                                                                                                 "capacity_and_space_management"])].copy()
    space_management_share_pivot = mask.pivot_table(index=agg_var_list,
                                                                        columns="space_management_type",
                                                                        values="building_id",
                                                                        aggfunc="count")
    space_management_share_pivot["total"] = space_management_share_pivot.sum(axis=1)

    for c in [x for x in space_management_share_pivot.columns if x != "total"]:
        space_management_share_pivot[c] = space_management_share_pivot[c] / space_management_share_pivot["total"]


    suffix_var = "_".join(agg_var_list)
    base_var = agg_var_list[0]
    output_dir = os.path.join(SUMMARY_TABLE_DIR,
                              nec_version,
                              ev_level,
                              ochre_var,
                              "space_management_type",
                              base_var)
    os.makedirs(output_dir, exist_ok=True)
    space_management_share_pivot.to_csv(os.path.join(output_dir,
                                                     f"space_management_type_by_{suffix_var}.csv"))

    return space_management_share_pivot

def get_load_control_type_count_shares_by_agg_var_list(load_control_df, agg_var_list, nec_version, ev_level, ochre_var):

    #########################################################################################
    # Subetting to least-cost solution across cases that have a panel management solution
    #########################################################################################
    solution_mask = load_control_df.loc[(load_control_df["panel_management_solution"] == True)
                                        & (load_control_df["detailed_panel_outcome"].isin(["capacity_management_only",
                                                                                           "capacity_and_space_management"]))
                                        & (~load_control_df["solution_id"].isin([7777, "7777"])) ].copy()

    #Confirming that there is one load control combo per building
    #########################################################################################
    #Adding names to loads
    #########################################################################################

    load_names = get_load_cols()
    load_ids = [x for x in range(0, len(load_names))]
    load_id_name_dict = {k: v for k, v in zip(load_ids, load_names)}

    solution_mask["circuit_pause_id"].replace(load_id_name_dict, inplace=True)
    solution_mask["secondary_cs_load_id"].replace(load_id_name_dict, inplace=True)

    #########################################################################################
    # Adding names to pause/share
    #########################################################################################

    solution_mask["circuit_pause"].replace({1:"circuit_pause",
                                            0:"null"},inplace=True)
    solution_mask["circuit_share"].replace({1: "circuit_share",
                                            0:"null"}, inplace=True)

    solution_mask[["circuit_pause","circuit_share","circuit_pause_id","secondary_cs_load_id"]].fillna("null",inplace=True)
    #########################################################################################
    # Combining text
    #########################################################################################
    solution_mask["pause_type"] = solution_mask["circuit_pause"].str.cat(solution_mask["circuit_pause_id"],sep='_')
    solution_mask["share_type"] = solution_mask["circuit_share"].str.cat(solution_mask["secondary_cs_load_id"], sep='_')

    cols = ["circuit_pause","circuit_share","pause_type","share_type","circuit_pause_id","secondary_cs_load_id"]
 

    ##################################################################
    group_var_list = agg_var_list + ["building_id", "solution_id"]
    solution_melt = pd.melt(solution_mask,
                            id_vars=group_var_list,
                            value_vars=["pause_type","share_type"],
                            value_name="control_name",
                            var_name="control_type")

    solution_melt.dropna(subset="control_name",inplace=True)
    ##################################################################
    #Combining the load control names
    ##################################################################

    pivot_index = agg_var_list + ["building_id", "solution_id"]
  

    agg_cols = agg_var_list + ["building_id"]
    solution_name_agg_df = solution_melt.groupby(by=agg_cols, as_index=False)["control_name"].agg(",".join)


    count_agg_cols = agg_var_list + ["control_name"]
    solution_name_agg_df["dummy"] = 1
    solution_name_count_df = solution_name_agg_df.groupby(by=count_agg_cols,as_index=False)["dummy"].sum()


    solution_name_count_df["total"] = solution_name_count_df.groupby(by=agg_var_list)["dummy"].transform("sum")
    solution_name_count_df["share"] = solution_name_count_df["dummy"] / solution_name_count_df["total"]
    solution_name_count_df.sort_values(by=["share"],ascending=False,inplace=True)


    suffix_var = "_".join(agg_var_list)
    base_var = agg_var_list[0]  # case or least-cost var
    output_dir = os.path.join(SUMMARY_TABLE_DIR,
                              nec_version,
                              ev_level,
                              ochre_var,
                              "control_type_and_count",
                              base_var)
    os.makedirs(output_dir, exist_ok=True)
    solution_name_count_df.to_csv(os.path.join(output_dir,
                                                   f"control_type_and_count_by_{suffix_var}.csv"))



def assign_control_type(circuit_pause, circuit_share):
    if circuit_pause > 0 and circuit_share > 0:
        return "pause_and_share"
    elif circuit_pause > 0 and circuit_share == 0:
        return "pause_only"
    elif circuit_share > 0 and circuit_pause == 0:
        return "share_only"
    else:
        return "error"


###############################################################################################################################
#Functions used in run_housing_stats
###############################################################################################################################

def get_home_characteristic_shares(screen_df,index_var_list,agg_var, nec_version, ev_level, ochre_var):

    screen_df["dummy"] = 1

    df_by_agg_vars = screen_df.pivot_table(index=index_var_list,
                                           columns=agg_var,
                                           values="dummy",
                                           aggfunc="sum")

    df_by_agg_vars["total"] = df_by_agg_vars.sum(axis=1)

    for c in [x for x in df_by_agg_vars.columns if x != "total"]:

        df_by_agg_vars[c] = df_by_agg_vars[c] / df_by_agg_vars["total"]

    suffix_var_list = index_var_list + [agg_var]
    suffix_var = "_".join(suffix_var_list)
    output_file_name = f"{agg_var}_by_{suffix_var}.csv"
    output_dir = os.path.join(SUMMARY_TABLE_DIR, nec_version, ev_level,
                              ochre_var, "housing_stats")
    os.makedirs(output_dir, exist_ok=True)

    df_by_agg_vars.to_csv(os.path.join(output_dir, output_file_name))

    return df_by_agg_vars


def get_capacity_and_space_gap_by_agg_var_list(panel_screen_df, agg_var_list, nec_version):
    panel_screen_df["dummy"] = 1
    constraint_var = f"constraint_type_{nec_version}"
    capacity_var = f"capacity_gap_kw_{nec_version}"
    amp_var = f"capacity_gap_A_{nec_version}"

    panel_screen_df[amp_var] = panel_screen_df[capacity_var] * 1000 / 240

    # Capacity gap
    capacity_group_var_list = [f"capacity_constraint_{nec_version}"] + agg_var_list
    capacity_gap_by_var_list = panel_screen_df.groupby(by=capacity_group_var_list)[amp_var].describe()

    # Space gap
    space_group_var_list = ["space_constraint"] + agg_var_list

    space_gap_by_var_list = panel_screen_df.groupby(by=space_group_var_list)["breaker_space_gap"].describe()

    ### Outputting files ###
    suffix_var_list = [x for x in agg_var_list if x not in ["nec_version", "nec_section", "ev_level"]]
    suffix_var = "_".join(suffix_var_list)
    base_var = suffix_var_list[0]

    # Setting up files
    capacity_output_dir = os.path.join(SUMMARY_TABLE_DIR, "capacity_gap",
                                       base_var)
    space_output_dir = os.path.join(SUMMARY_TABLE_DIR, "space_gap", base_var)
    os.makedirs(capacity_output_dir, exist_ok=True)
    os.makedirs(space_output_dir, exist_ok=True)

    capacity_gap_by_var_list.to_csv(os.path.join(capacity_output_dir,
                                                 f"capacity_gap_by_{suffix_var}.csv"))

    space_gap_by_var_list.to_csv(os.path.join(space_output_dir,
                                              f"space_gap_by_{suffix_var}.csv"))



###############################################################################################################################
#Functions used in create_analysis_inputs
###############################################################################################################################


def compare_baseline_and_lc_by_var(baseline_df, lc_df,comparison_var, agg_var_list, case_name_lookup,nec_version,ev_level,ochre_var,lc_var):

    lookup_dir = "H:\Shared drives\Panel upgrade TEA\data\lookups"

    #####################################################
    #Bringing var into columns to facilitate comparison
    #####################################################
    lc_pivot = pd.pivot(lc_df,
                        index="building_id",
                              columns="case",
                              values=comparison_var).reset_index()

    #####################################################
    #Adding the baseline version of the variable
    #####################################################
    #Renaming column for baseline
    baseline_comparison_var = f"{comparison_var}_baseline"
    baseline_df.rename(columns={comparison_var:baseline_comparison_var}, inplace=True)
    baseline_keep_cols = ["building_id",baseline_comparison_var] + agg_var_list

    baseline_df["dummy"] = 1
    #Merging the baseline data
    comparison_df = baseline_df[baseline_keep_cols].merge(lc_pivot,on=["building_id"],how="left")

    ###########################################################
    #Calculating the difference between baseline and LC by case
    ###########################################################

    for c in comparison_df.columns :
        comparison_list = ["building_id", baseline_comparison_var] + agg_var_list
        if c  in comparison_list:
            continue
        else:
            #Delta
            comparison_df[c] = comparison_df[c] - comparison_df[baseline_comparison_var]


    ############################################################
    #Summarizing differences
    ############################################################
    case_names = [x for x in lc_df["case"].unique()]
    stats_by_panel_bin = comparison_df.groupby(by=agg_var_list,as_index=False).median()

    counts_by_agg_vars = comparison_df.groupby(by=agg_var_list,as_index=False).count()


    val_var = f"{comparison_var}_delta"
    stats_by_panel_bin_melt = pd.melt(stats_by_panel_bin,
                                      id_vars=agg_var_list,
                                      value_vars=case_names,
                                      var_name="case",
                                      value_name=val_var)

    count_melt = pd.melt(counts_by_agg_vars,
                         id_vars=agg_var_list,
                         value_vars=case_names,
                         var_name="case",
                         value_name="count")

    stats_by_panel_bin_melt = stats_by_panel_bin_melt.merge(count_melt[["case","count"]],on="case",how="left")
    stats_by_panel_bin_melt = stats_by_panel_bin_melt.merge(case_name_lookup,on="case",how="left")


    detailed_stats = comparison_df.describe()


    ##############################################################
    #Outputting results
    ##############################################################
    agg_var_suffix = "_".join(agg_var_list)

    output_dir = os.path.join(SUMMARY_TABLE_DIR, nec_version, ev_level,
                              ochre_var, "alt_tech_gap", lc_var,"space_and_capacity_deltas")
    os.makedirs(output_dir, exist_ok=True)

    stats_by_panel_bin_melt.to_csv(os.path.join(output_dir,f"median_{comparison_var}_delta_{agg_var_suffix}_{lc_var}.csv"))
    detailed_stats.to_csv(os.path.join(output_dir,f"detailed_{comparison_var}_delta_stats_by_{agg_var_suffix}_{lc_var}.csv"))



###############################################################################################################################
#Function used in run_solution_cat_shares
###############################################################################################################################

def lc_share_bau_panel_mgmt(outcome_df,lc_var, nec_version, ev_level, ochre_status):

    ### Adding binary variables ###
    mgmt_cols = ["capacity_management_only","space_management_only","capacity_and_space_management","smart_panel"]
    outcome_df["has_panel_mgmt"] = outcome_df["detailed_panel_outcome"].apply(lambda x: True if x in mgmt_cols else False )

    outcome_df["has_replacement"] = outcome_df["detailed_panel_outcome"].eq("replacement")

    outcome_df["lc_has_mgmt"] = outcome_df[lc_var] * outcome_df["has_panel_mgmt"] #* outcome_df["bau_replaced"] *  outcome_df["in_baseline_scenario"]
    outcome_df["lc_has_alt_tech"] = outcome_df[lc_var] * outcome_df["case"].ne(2) *outcome_df["case"].ne(20)
    outcome_df["lc_has_83"] = outcome_df[lc_var] * outcome_df["nec_section"].eq(83)
    outcome_df["lc_keeps_existing"] = outcome_df[lc_var] * outcome_df["case"].eq(20)


    outcome_df["dummy"] = 1
    bau_replaced_mask = outcome_df.loc[(outcome_df["bau_replaced"]==True)
                                       & (outcome_df["has_replacement"]==False)
                                       & (outcome_df[lc_var]==True)].copy()

    count_by_stat = bau_replaced_mask.groupby(by=["lc_keeps_existing","lc_has_mgmt","lc_has_alt_tech","lc_has_83"],as_index=False)["dummy"].sum()

    count_by_stat["total"] = count_by_stat["dummy"].sum()
    count_by_stat["share"] = count_by_stat["dummy"] / count_by_stat["total"]

    output_dir = os.path.join(SUMMARY_TABLE_DIR, nec_version, ev_level,
                              ochre_status, "solution_shares", lc_var)
    os.makedirs(output_dir, exist_ok=True)

    count_by_stat.to_csv(os.path.join(output_dir,f"solution_cat_breakdown_{lc_var}.csv"))



###############################################################################################################################
#Function for comparing NEC calculations
###############################################################################################################################
def compare_nec_calcs(outcome_df, filter_var, filter_val, agg_var_list):

   
    #Restricting to homes in baseline with replacements
    mask = outcome_df.loc[
                            (outcome_df[filter_var] == filter_val)
                         # (outcome_df[filter_var]==True)
    ]

    index_var_list = agg_var_list + ["building_id","case"]
    load_calc_by_nec = mask.pivot(index=index_var_list,
                                  columns="nec_section",
                                  values = ["load_total_pre_upgrade_VA_220","load_total_post_upgrade_VA_220"]).reset_index()

    #Comparing 83 and 87 before and after upgrade
    load_calc_by_nec["83_lower_pre"] = load_calc_by_nec[("load_total_pre_upgrade_VA_220",83)].lt(load_calc_by_nec[("load_total_pre_upgrade_VA_220",87)])
    load_calc_by_nec["83_lower_post"] = load_calc_by_nec[("load_total_post_upgrade_VA_220", 83)].lt(load_calc_by_nec[("load_total_post_upgrade_VA_220", 87)])
    load_calc_by_nec["83_minus_87_pre"] = load_calc_by_nec[("load_total_pre_upgrade_VA_220", 83)] - load_calc_by_nec[("load_total_pre_upgrade_VA_220", 87)]
    load_calc_by_nec["83_minus_87_post"] = load_calc_by_nec[("load_total_post_upgrade_VA_220", 83)] - load_calc_by_nec[("load_total_post_upgrade_VA_220", 87)]

    #Calculating the delta pre and post
    load_calc_by_nec["83_delta"] = load_calc_by_nec[("load_total_post_upgrade_VA_220", 83)] - load_calc_by_nec[("load_total_pre_upgrade_VA_220", 83)]
    load_calc_by_nec["87_delta"] = load_calc_by_nec[("load_total_post_upgrade_VA_220", 87)] - load_calc_by_nec[("load_total_pre_upgrade_VA_220", 87)]
    load_calc_by_nec["83_demand_factor_advantage"] = load_calc_by_nec["87_delta"] - load_calc_by_nec["83_delta"]
    load_calc_by_nec["demand_factor_savings_larger"] = load_calc_by_nec["83_demand_factor_advantage"].gt(load_calc_by_nec["83_minus_87_pre"])

    #Calculating medians
    lower_load_agg = load_calc_by_nec.groupby(by=agg_var_list)[[("83_lower_pre",""),("83_lower_post","")]].aggregate(["sum","count"]) #/len(load_calc_by_nec)
    lower_load_agg["83_minus_87_pre_median"] = load_calc_by_nec.groupby(by=agg_var_list)["83_minus_87_pre"].median().values
    lower_load_agg["83_minus_87_post_median"] = load_calc_by_nec.groupby(by=agg_var_list)["83_minus_87_post"].median().values
    lower_load_agg["83_demand_factor_advantage_median"] = load_calc_by_nec.groupby(by=agg_var_list)["83_demand_factor_advantage"].median().values
    lower_load_agg["demand_factor_savings_larger"] = load_calc_by_nec.groupby(by=agg_var_list)["demand_factor_savings_larger"].sum().values

    lower_load_agg["83_delta_median"] = load_calc_by_nec.groupby(by=agg_var_list)["83_delta"].median().values
    lower_load_agg["87_delta_median"] = load_calc_by_nec.groupby(by=agg_var_list)["87_delta"].median().values

    #Calculating shares
    lower_load_agg[("83_lower_pre","","share")] = lower_load_agg["83_lower_pre","","sum"] / lower_load_agg["83_lower_pre","","count"]
    lower_load_agg[("83_lower_post", "", "share")] = lower_load_agg["83_lower_post", "", "sum"] / lower_load_agg["83_lower_post", "", "count"]
    lower_load_agg[("demand_factor_savings_larger","","share")] = lower_load_agg[("demand_factor_savings_larger","","")] / lower_load_agg["83_lower_post", "", "count"]

    #Outputting results
    suffix_var = "_".join(agg_var_list)
    output_file_name = f"nec_calc_comparison_bau_replaced_no_replacement_by_{filter_var}_{suffix_var}_{nec_version}.csv"

    os.makedirs(os.path.join(SUMMARY_TABLE_DIR,"nec_calc_comparison"),exist_ok=True)
    lower_load_agg.to_csv(os.path.join(SUMMARY_TABLE_DIR,"nec_calc_comparison",output_file_name))


def compare_nec_sections(outcome_df, filter_var, filter_val, agg_var_list, nec_version, ev_level, ochre_status):

    #Creating useful flags
    # outcome_df["no_replacement"] = ~outcome_df["detailed_panel_outcome"].eq("replacement")
    # outcome_df["lc_solution_wo_replacement"] = outcome_df[lc_var] * outcome_df["no_replacement"]
    #
    # outcome_df["has_lc_solution_wo_replacement"] = outcome_df.groupby(by=["building_id",
    #                                                        "case"])["lc_solution_wo_replacement"].transform("sum")
    #Restricting to homes in baseline with replacements
    mask = outcome_df.loc[
                            (outcome_df[filter_var] == filter_val)
                         # (outcome_df[filter_var]==True)
    ]

    index_var_list = agg_var_list + ["building_id","case"]
    load_calc_by_nec = mask.pivot(index=index_var_list,
                                  columns="nec_section",
                                  values = ["load_total_pre_upgrade_VA_220","load_total_post_upgrade_VA_220"]).reset_index()

    #Comparing 83 and 87 before and after upgrade
    load_calc_by_nec["83_lower_pre"] = load_calc_by_nec[("load_total_pre_upgrade_VA_220",83)].lt(load_calc_by_nec[("load_total_pre_upgrade_VA_220",87)])
    load_calc_by_nec["83_lower_post"] = load_calc_by_nec[("load_total_post_upgrade_VA_220", 83)].lt(load_calc_by_nec[("load_total_post_upgrade_VA_220", 87)])
    load_calc_by_nec["83_minus_87_pre"] = load_calc_by_nec[("load_total_pre_upgrade_VA_220", 83)] - load_calc_by_nec[("load_total_pre_upgrade_VA_220", 87)]
    load_calc_by_nec["83_minus_87_post"] = load_calc_by_nec[("load_total_post_upgrade_VA_220", 83)] - load_calc_by_nec[("load_total_post_upgrade_VA_220", 87)]

    #Calculating the delta pre and post
    load_calc_by_nec["83_delta"] = load_calc_by_nec[("load_total_post_upgrade_VA_220", 83)] - load_calc_by_nec[("load_total_pre_upgrade_VA_220", 83)]
    load_calc_by_nec["87_delta"] = load_calc_by_nec[("load_total_post_upgrade_VA_220", 87)] - load_calc_by_nec[("load_total_pre_upgrade_VA_220", 87)]
    load_calc_by_nec["83_demand_factor_advantage"] = load_calc_by_nec["87_delta"] - load_calc_by_nec["83_delta"]
    load_calc_by_nec["demand_factor_savings_larger"] = load_calc_by_nec["83_demand_factor_advantage"].gt(load_calc_by_nec["83_minus_87_pre"])

    #Calculating medians
    lower_load_agg = load_calc_by_nec.groupby(by=agg_var_list)[[("83_lower_pre",""),("83_lower_post","")]].aggregate(["sum","count"]) #/len(load_calc_by_nec)
    lower_load_agg["83_minus_87_pre_median"] = load_calc_by_nec.groupby(by=agg_var_list)["83_minus_87_pre"].median().values
    lower_load_agg["83_minus_87_post_median"] = load_calc_by_nec.groupby(by=agg_var_list)["83_minus_87_post"].median().values
    lower_load_agg["83_demand_factor_advantage_median"] = load_calc_by_nec.groupby(by=agg_var_list)["83_demand_factor_advantage"].median().values
    lower_load_agg["demand_factor_savings_larger"] = load_calc_by_nec.groupby(by=agg_var_list)["demand_factor_savings_larger"].sum().values

    lower_load_agg["83_delta_median"] = load_calc_by_nec.groupby(by=agg_var_list)["83_delta"].median().values
    lower_load_agg["87_delta_median"] = load_calc_by_nec.groupby(by=agg_var_list)["87_delta"].median().values

    #Calculating shares
    lower_load_agg[("83_lower_pre","","share")] = lower_load_agg["83_lower_pre","","sum"] / lower_load_agg["83_lower_pre","","count"]
    lower_load_agg[("83_lower_post", "", "share")] = lower_load_agg["83_lower_post", "", "sum"] / lower_load_agg["83_lower_post", "", "count"]
    lower_load_agg[("demand_factor_savings_larger","","share")] = lower_load_agg[("demand_factor_savings_larger","","")] / lower_load_agg["83_lower_post", "", "count"]

    #Outputting results
    suffix_var = "_".join(agg_var_list)
    output_file_name = f"nec_calc_comparison_bau_replaced_no_replacement_by_{filter_var}_{suffix_var}_{nec_version}.csv"

    os.makedirs(os.path.join(SUMMARY_TABLE_DIR,nec_version,ev_level, ochre_status,"nec_calc_comparison"),exist_ok=True)
    lower_load_agg.to_csv(os.path.join(SUMMARY_TABLE_DIR,nec_version,ev_level,ochre_status,"nec_calc_comparison", output_file_name))


def compare_nec_versions(lc_df_2023,lc_df_2026,filter_var,nec_version, ev_level, ochre_status):

    #Removing NEC version from index
    lc_df_2023.reset_index(drop=False,inplace=True)
    lc_df_2026.reset_index(drop=False,inplace=True)

    index_cols = ["ev_level","case","building_id"]
    lc_df_2023.set_index(index_cols, inplace=True)
    lc_df_2026.set_index(index_cols, inplace=True)

    #Selecting columns to compare
    lc_cols = ["load_total_pre_upgrade_VA_220",
              "load_total_post_upgrade_VA_220"]

    #Comparing homes that were in least-upfront cost scenario (2023)
    lc_mask_2023 = lc_df_2023.loc[(lc_df_2023[filter_var]==True)
                               ].copy()

   
    comparison_df = lc_mask_2023[lc_cols].join(lc_df_2026,lsuffix="_2023", rsuffix="_2026",how="left")




    #Calculating the delta
    comparison_df["pre_upgrade_delta"] = comparison_df["load_total_pre_upgrade_VA_220_2026"] - comparison_df["load_total_pre_upgrade_VA_220_2023"]
    comparison_df["post_upgrade_delta"] = comparison_df["load_total_post_upgrade_VA_220_2026"] - comparison_df["load_total_post_upgrade_VA_220_2023"]

    delta_stat_df = comparison_df[["pre_upgrade_delta","post_upgrade_delta"]].describe()

    output_file_name = f"nec_calc_comparison_stats_{filter_var}.csv"
    os.makedirs(os.path.join(SUMMARY_TABLE_DIR,nec_version,ev_level,ochre_status, "nec_calc_comparison",),exist_ok=True)
    delta_stat_df.to_csv(os.path.join(SUMMARY_TABLE_DIR,nec_version,ev_level,ochre_status,"nec_calc_comparison",output_file_name))



###############################################################################################################################
#Functions used in create_analysis_inputs
###############################################################################################################################


def exclude_failed_simulations(base_df, exclude):
    ### Loading file that tracks failed simulations ###
    data_dir = r"H:\Shared drives\Panel upgrade TEA\data\resstock_runs\full_run_550k_20240820\failed_building_id"

    failed_id_df = pd.read_csv(os.path.join(data_dir, "failed_building_id_total.csv"))
    # failed_id_df.rename(columns={"All":"building_id"},inplace=True)
    failed_id_df["has_failed_sim"] = True
    failed_id_df.set_index("building_id", inplace=True)

    ### Adding flag ###
    base_df = base_df.join(failed_id_df, on="building_id", how="left")
    base_df["has_failed_sim"].fillna(False, inplace=True)

    if exclude == True:
        mask = base_df.loc[(base_df["has_failed_sim"] == False)].copy()
        mask.drop("has_failed_sim",axis=1,inplace=True)
        return mask
    else:
        return base_df


def add_least_cost_flag(base_df, least_cost_case_df):
    # least_cost_case_df.reset_index(drop=False, inplace=True)
    lc_case_cols = ["least_upfront_cost_case",
                    "least_upfront_cost_case_mod",
                    "least_upfront_cost_nec_section_mod",
                    "least_upfront_cost_case_mod_2",

                    "least_lifecycle_cost_case",
                    "least_lifecycle_cost_case_mod",
                    "least_lifecycle_cost_nec_section_mod",
                    "least_lifecycle_cost_case_mod_2",

                    "least_lifecycle_cost_case_no_env",

                    "detailed_panel_outcome",
                    "in_baseline_scenario",
                    "bau_replaced"]
  

    output_df = base_df.join(least_cost_case_df[lc_case_cols],
                             on=["nec_version", "ev_level", "case", "nec_section", "building_id"],
                             how="inner")

    return output_df


def add_building_data(output_df, baseline_df):
    # Building columns to add to results
    baseline_cols = ["area_median_income",
                     "census_division",
                     "census_region",
                     "federal_poverty_level",
                     "geometry_building_type_recs",
                     "geometry_floor_area",
                     "has_pv",
                     "heating_fuel",
                     "hvac_cooling_type",
                     "state",
                     "vintage",
                     "water_heater_fuel",
                     # "major_elec_load_count",
                     "county",
                     "all_elec_baseline"
                     ]
  
    input_baseline_cols = [x for x in baseline_cols if x not in output_df.columns]  # + ["building_id"]
    
  
    output_df = output_df.join(baseline_df[input_baseline_cols],
                               on="building_id",
                               how="inner")

    return output_df


def add_panel_data(output_df, panel_screen_df):
    # removing cols that are already in output df
    input_panel_cols = [x for x in panel_screen_df.columns if x not in output_df.columns]  # + ["building_id","case"]

    # Adding columns
    output_df = output_df.join(panel_screen_df[input_panel_cols],
                               on=["nec_version", "ev_level", "case", "nec_section", "building_id"],
                               how="inner")
    return output_df


def add_breaker_bin(panel_screen_df, breaker_var):
    breaker_bin_labels = ["0", "1", "2", "3", "4", "5_10", "10+"]
    breaker_bins = [0, 1, 2, 3, 4, 5, 10, np.inf]
    breaker_bin_var = f"{breaker_var}_bin"

    panel_screen_df[breaker_bin_var] = pd.cut(panel_screen_df[breaker_var],
                                              bins=breaker_bins,
                                              labels=breaker_bin_labels,
                                              include_lowest=True,
                                              right=False)
    return panel_screen_df


def add_space_management_type(panel_management_solutions_df):
    # Adding space management type
    space_measures = ["circuit_share_breaker", "subpanel", "multi_breaker", "reorg"]
    multi_breaker_measures = ["tandem_breaker", "triplex_breaker", "quad_breaker"]
    panel_management_solutions_df["multi_breaker"] = panel_management_solutions_df[multi_breaker_measures].sum(axis=1)

    # Turning binary representation of combinations into strings
    def get_combination(row):
        combination = '_'.join([col for col in space_measures if row[col] > 0])
        return combination if combination else np.nan

    # Create a new column with the categorical combinations
    panel_management_solutions_df["space_management_type"] = panel_management_solutions_df.apply(get_combination,
                                                                                                 axis=1)

    return panel_management_solutions_df


def get_load_cols():

    load_names = ["water_heater", "dryer", "range_oven", "hot_tub_spa", "pool_heater", "evse"]
    new_load_cols = [f"new_load_{l}" for l in load_names]
    existing_load_cols = [f"existing_load_{l}" for l in load_names] + ["existing_load_well_pump", "existing_load_pool_pump"]
    existing_load_cols.remove("existing_load_evse")
    all_load_cols = new_load_cols + existing_load_cols

    return all_load_cols


