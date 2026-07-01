import set_version_control as svc

analysis_version_var = svc.analysis_version
########################################################################################################################
#Input variables for panel outcome calculations
########################################################################################################################



panel_outcome_base_var_list_for_list = [

    ["in_baseline_scenario"],
    ["least_lifecycle_cost_case_mod_2"],
    ["least_upfront_cost_case_mod_2"],

    ]

panel_outcome_agg_var_list_input_vars = [
                                        [],
                                        ["predicted_panel_amp_bin"],
                                        ["predicted_panel_amp_bin_simp"],
                                        ["state"],
                                        ["constraint_type"],
                                        ["heating_fuel"],
                                        ["census_region"],
                                        ["bau_replaced"],
                                        ["bau_replaced","predicted_panel_amp_bin"],
                                        ["bau_replaced","constraint_type"],

                          

]

########################################################################################################################
#Input variables for panel constraints
########################################################################################################################
panel_constraint_base_var_list_for_list = [ 
                                        ["in_baseline_scenario"],
                                        ["least_lifecycle_cost_case_mod_2"],
                                        ["least_upfront_cost_case_mod_2"]
                                        ]


panel_constraint_agg_var_list_input_vars = [["predicted_panel_amp_bin"],
                                         ["predicted_panel_amp_bin"],
                                         ["state"],
                                         ["heating_fuel"],
                                         ["census_region"]]

########################################################################################################################
#Input variables for least-cost shares
########################################################################################################################

least_cost_share_var_list = ["least_lifecycle_cost_case_mod_2",
                             "least_upfront_cost_case_mod_2",
                           ]


least_cost_share_agg_var_list = [["bau_replaced","has_replacement"]
                                 ]


########################################################################################################################
#Input variables for space and capacity management
########################################################################################################################
capacity_space_management_base_var_list_list = [["least_lifecycle_cost_case_mod_2"],
                                                ["least_upfront_cost_case_mod_2"],

    
]

capacity_space_management_agg_var_list_input_vars = [["bau_replaced"]
                                                     ]
########################################################################################################################
#Input variables for cost deltas
########################################################################################################################
bau_cost_delta_least_cost_var_list =  [
                                    "least_lifecycle_cost_case_mod_2",
                                    "least_upfront_cost_case_mod_2",
                            
]


lc_and_nec_savings_agg_var_list = [
                                  
                                    ["bau_replaced","lc_has_replacement"]

]


########################################################################################################################
#Input variables for sensitivity_analyses
########################################################################################################################

sensitivity_base_var_list_for_list = [

    ["least_lifecycle_cost_case_mod_2"],
    ["least_upfront_cost_case_mod_2"],
 
    ]


sensitivity_agg_var_dict = {"sensitivity_breaker_space":[["breaker_space_prob"],
                                                         ["predicted_panel_amp_bin","breaker_space_prob"],
                                                         ["breaker_space_prob","breaker_space_gap_bin"],
                                                
                                                         ],
                            "sensitivity_cost_load_control":[["cost_sensitivity_factor"],
                                                             ["cost_sensitivity_factor","predicted_panel_amp_bin"]],
                            "sensitivity_cost_space_mgmt":[["cost_sensitivity_factor"],
                                                           ["cost_sensitivity_factor","breaker_space_gap_bin"],
                                                           ["cost_sensitivity_factor","available_panel_slots_bin"]],

                            "sensitivity_cost_panel_rplcmt":[["cost_sensitivity_factor"],
                                                             ["cost_sensitivity_factor","predicted_panel_amp_bin"]],
                            "sensitivity_cost_smart_panel":[["cost_sensitivity_factor"],
                                                            ["cost_sensitivity_factor","predicted_panel_amp_bin"]],
                            "sensitivity_cost_lpe":[["cost_sensitivity_factor"]],
                     
                            }

sensitivity_var_dict = {"sensitivity_breaker_space":"breaker_space_prob",
                        "sensitivity_cost_load_control":"cost_sensitivity_factor",
                        "sensitivity_cost_space_mgmt":"cost_sensitivity_factor",
                        "sensitivity_cost_panel_rplcmt":"cost_sensitivity_factor",
                        "sensitivity_cost_smart_panel":"cost_sensitivity_factor",
                        "sensitivity_cost_lpe":"cost_sensitivity_factor",
                        "sensitivity_base_wh_screen":"sensitivity_base_wh_screen",
                        "sensitivity_strict_wh_screen":"sensitivity_strict_wh_screen",
                        "sensitivity_med_wh_screen":"sensitivity_med_wh_screen"
                        }


