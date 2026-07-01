import os
import pandas as pd
import seaborn as sn
import matplotlib.pyplot as plt
import numpy as np
import set_version_control as svc
import plotly.graph_objects as go
from PIL import Image,ImageDraw, ImageFont

#Inputs parameter
analysis_version_var = svc.analysis_version
########################################################################################################################
# Directories
########################################################################################################################
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) #Directory containing the current script
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))

INPUT_DATA_DIR = os.path.join(REPO_ROOT,"input_data")

LOOKUP_DIR = os.path.join(INPUT_DATA_DIR,"lookups")
SUMMARY_TABLE_DIR =  os.path.join(REPO_ROOT,"summary_tables",analysis_version_var)
FIGURE_DIR = os.path.join(REPO_ROOT,"figures", analysis_version_var)


########################################################################################################################
#Utility functions
########################################################################################################################

def get_outcome_name_lookup():

    outcome_dict = {"no_action": "Keep existing\n(no management)",
                    "space_management_only": "Management\n(space only)",#Space mgmt. only",
                    "capacity_management_only": "Management\n(capacity only)",#Capacity mgmt. only",
                    "capacity_and_space_management": "Management\n(capacity\nand space)",#"Capacity and space\nmgmt.",
                    "replacement": "Replacement",
                    "smart_panel": "Smart panel",
                    }

    return outcome_dict

def case_name_lookup():
    case_name_lookup = pd.read_csv(os.path.join(LOOKUP_DIR,
                                                "case_name_lookup.csv"))

    case_name_lookup["case_name"] = case_name_lookup["upgrade_name"]
    case_name_lookup.set_index("case")

    lookup_dict = case_name_lookup.to_dict()["case_name"]

    #Lifecycle
    lookup_dict["least_lifecycle_cost_case_mod"] = "Least lifecycle cost (excluding existing backup cases)"
    lookup_dict["least_lifecycle_cost_case"] = "Least lifecycle cost (including existing back up cases)"
    lookup_dict["least_lifecycle_cost_case_no_env"] = "Least lifecycle cost (no cases with envelope)"


    #Upfront
    lookup_dict["least_upfront_cost_case_mod"] = "Least upfront cost (excluding existing back up cases)"
    lookup_dict["least_upfront_cost_case"] = "Least upfront cost (including existing back up cases)"
    lookup_dict["least_upfront_cost_case_no_env"] = "Least upfront cost (no cases with envelope)"

    return lookup_dict



########################################################################################################################
#Panel outcomes
########################################################################################################################
def plot_panel_outcome_for_paper_v3(baseline_panel_df,
                                    lc_upfront_panel_df,
                                    lc_lifecycle_panel_df,
                                    national_baseline_df,
                                    national_upfront_df,
                                    national_lifecycle_df,
                                    nec_version,
                                    suffix_var
                                    ):

    ###########################################################
    #Setting up combined dataframes
    ###########################################################
    #Adding national data to panel outcome data
    national_baseline_df["predicted_panel_amp_bin_simp"] = "All buildings"
    national_upfront_df["predicted_panel_amp_bin_simp"] = "All buildings"
    national_lifecycle_df["predicted_panel_amp_bin_simp"] = "All buildings"


    #Baseline
    baseline_outcome_df = pd.concat([national_baseline_df,baseline_panel_df],axis=0)

    #Least-upfront cost
    lc_upfront_outcome_df = pd.concat([national_upfront_df,lc_upfront_panel_df],axis=0)

    #Least-lifecycle cost
    lc_lifecycle_outcome_df = pd.concat([national_lifecycle_df, lc_lifecycle_panel_df], axis=0)

    ###########################################################
    # Setting up masks
    ###########################################################

    def get_formatted_mask(df):

        outcome_name_dict = {"no_action": "Keep existing\n(no management)",
                             "space_management_only": "Management\n(space only)",
                             "capacity_management_only": "Management\n(capacity only)",
                             "capacity_and_space_management": "Management\n(capacity and space)",
                             "smart_panel": "Smart panel",
                             "replacement": "Replacement",
                             }

        panel_amp_dict = {"100": "100A",
                          "101-199": "101-199A",
                          "200": "200A",
                          "201+": "201+A",
                          "<100": "<100A",
                          "All buildings": "All panel ratings"
                          }

        df["predicted_panel_amp_bin_simp"] = df["predicted_panel_amp_bin_simp"].replace(panel_amp_dict)
        df.rename(columns=outcome_name_dict, inplace=True)

        return df

    baseline_outcome_mask = get_formatted_mask(df=baseline_outcome_df)
    lc_upfront_outcome_mask = get_formatted_mask(df=lc_upfront_outcome_df)
    lc_lifecycle_outcome_mask = get_formatted_mask(df=lc_lifecycle_outcome_df)

  
    plot_cols = ["Keep existing\n(no management)",
                 "Management\n(space only)",
                 "Management\n(capacity only)",
                 "Management\n(capacity and space)",
                 "Smart panel",
                 "Replacement"
                 ]
    color_input_list = sn.color_palette("Paired", n_colors=len(plot_cols))

    ############################################################
    #No capacity management in BAU
    ############################################################
    bau_set_to_replace_cols = ["Management\n(space only)",
                               "Management\n(capacity only)",
                               "Management\n(capacity and space)",
                               "Smart panel"
                               ]

    replacement_sum_cols = bau_set_to_replace_cols + ["Replacement"]

    baseline_outcome_mask["Replacement"] = baseline_outcome_mask[replacement_sum_cols].sum(axis=1)

    for c in bau_set_to_replace_cols:
        baseline_outcome_mask[c] = 0


    ################################################################################
    #Recombining_scenarios
    ################################################################################
    solution_mask_list = [baseline_outcome_mask,lc_upfront_outcome_mask,lc_lifecycle_outcome_mask]
    ################################################################################
    #Adding unit to panel capacity values
    #################################################################################
 
    #################################################################################
    ### Plotting ###
    #################################################################################

    ### Setting up figure ###

    agg_var_values = ["All panel ratings","200A","100A"]
    agg_var_cat_count = len(agg_var_values)
    title_var_list = ["Baseline\nscenario","Least-upfront-cost\nscenario","Least-lifecycle-cost\nscenario"]
    if suffix_var == "lc_mod_2":
        filter_var_list = ["in_baseline_scenario", "least_upfront_cost_case_mod_2", "least_lifecycle_cost_case_mod_2"]
    else:
        filter_var_list = ["in_baseline_scenario", "least_upfront_cost_case_mod", "least_lifecycle_cost_case_mod"]
    fig, axes = plt.subplots(nrows=agg_var_cat_count, ncols=len(solution_mask_list), figsize=(14,14))

    ### Plotting each subplot ###
    size_var = 18

    for i, solution_mask in enumerate(solution_mask_list):

        for row_num in range(0, agg_var_cat_count):
      
            agg_var_input = agg_var_values[row_num]
            filter_var = filter_var_list[i]

            mask = solution_mask.loc[(solution_mask["predicted_panel_amp_bin_simp"] == agg_var_input)
                                     & (solution_mask[filter_var]==True)].copy()
   
            if agg_var_cat_count > 1:
                g = mask[plot_cols].plot(kind="bar", stacked=True, color=color_input_list, ax=axes[row_num,i], legend=None,alpha=0.75)
            else:
                g = mask[plot_cols].plot(kind="bar", stacked=True, color=color_input_list, ax=axes, legend=None,alpha=0.75)

            ### Data Labels ###
            for c in g.containers:
                # Optional: if the segment is small or 0, customize the labels
                labels = ['{:,.0%}'.format(v.get_height()) if v.get_height() > 0 else '' for v in c]
                # remove the labels parameter if it's not needed for customized labels
                g.bar_label(c, labels=labels, label_type='center', size=size_var - 4)

            ### Axis formatting ###

            #Y axis
            y_ticks = [y for y in np.arange(0, 1.2, 0.2)]
            y_tick_labels = ['{:,.0%}'.format(y) for y in y_ticks]
            axes[row_num,i].set_yticks(ticks=y_ticks, labels=y_tick_labels, fontsize=size_var - 2)


            #Y label
            y_label = f"{agg_var_input}\nShare of projects"
            axes[row_num,i].set_ylabel(y_label, size=size_var - 2)
            axes[row_num,i].set_xticks(ticks=[0], labels=[""])

            #Title
            axes[row_num,i].set_title(title_var_list[i],size=size_var-2)
 

    ##########################################################
    #Formatting legends and subplots
    ##########################################################

    axes[0,0].legend(bbox_to_anchor=(4.3, -2.9),
                ncols=6,
                columnspacing=0.25,
                fontsize=size_var - 4)

    plt.subplots_adjust(left=0.1,wspace=0.5,hspace=0.4,bottom=0.1)
    #
    #################################################################################
    # Writing file
    #################################################################################

    fig_name = f"panel_outcome_by_panel_bin_simp_nec_{nec_version}_L2_post_ochre_transposed_{suffix_var}.png"
  
    plt.savefig(os.path.join(FIGURE_DIR,fig_name))
     
    plt.close()


def plot_panel_outcome_by_nec_version(baseline_df, upfront_df, lifecycle_df, suffix_var):


    ############################################################
    # No capacity management in BAU
    ############################################################
    bau_set_to_replace_cols = ["space_management_only",
                               "capacity_management_only",
                               "capacity_and_space_management",
                               "smart_panel"
                               ]

    replacement_sum_cols = bau_set_to_replace_cols + ["replacement"]
    baseline_df["replacement"] = baseline_df[replacement_sum_cols].sum(axis=1)

    for c in bau_set_to_replace_cols:
        baseline_df[c] = 0

    ###########################################################
    #Combining data into a single dataframe
    ###########################################################
    #Tracking the scenario
    baseline_df["scenario"] = "Baseline scenario"
    upfront_df["scenario"] = "Least-upfront-cost scenario"
    lifecycle_df["scenario"] = "Least-lifecycle-cost scenario"

    outcome_df = pd.concat([baseline_df,
                            upfront_df,
                            lifecycle_df])

    ###########################################################
    #Formatting columns
    ###########################################################

    #Adding the NEC year into the scenario
    outcome_df["scenario_and_year"] = outcome_df.apply(lambda x: f"{x['scenario']}\n{x['nec_year']}", axis=1)


    #Renaming the panel outcome
    outcome_name_dict = {"no_action": "Keep existing\n(no management)",
                         "space_management_only": "Management\n(space only)",
                         "capacity_management_only": "Management\n(capacity only)",
                         "capacity_and_space_management": "Management\n(capacity and space)",
                         "smart_panel": "Smart panel",
                         "replacement": "Replacement",
                         }
    outcome_df.rename(columns=outcome_name_dict, inplace=True)

    #################################################################################
    ### Plotting ###
    #################################################################################

    #Setting up subplots
    fig, axes = plt.subplots(nrows=3,ncols=2,  figsize=(8, 12))

    #Columns to plot
    plot_cols = [x for x in outcome_name_dict.values()]

    #Colors
    color_input_list = sn.color_palette("Paired", n_colors=len(plot_cols))

    #Default size for chart elements
    size_var = 16

    scenario_name_list = ["Baseline scenario","Baseline scenario",
                     "Least-upfront-cost scenario","Least-upfront-cost scenario",
                     "Least-lifecycle-cost scenario","Least-lifecycle-cost scenario"]

    scenario_var_list = ["in_baseline_scenario","in_baseline_scenario",
                         "least_upfront_cost_case_mod","least_upfront_cost_case_mod",
                         "least_lifecycle_cost_case_mod","least_lifecycle_cost_case_mod"]

    if suffix_var == "lc_mod_2":
        scenario_var_list = ["in_baseline_scenario", "in_baseline_scenario",
                             "least_upfront_cost_case_mod_2", "least_upfront_cost_case_mod_2",
                             "least_lifecycle_cost_case_mod_2", "least_lifecycle_cost_case_mod_2"]

    nec_year_list = ["2023","2026"]*3

    title_var_list = [f"{scenario}\n({nec_var} NEC)" for scenario, nec_var in zip(scenario_name_list,
                                                                              nec_year_list)]
    ### Plotting each subplot ###
    for i, ax in enumerate(axes.flat):

        #2023 on left side of plot
        nec_year = "2023" if i%2 == 0 else "2026"

        scenario = scenario_name_list[i]
        scenario_var = scenario_var_list[i]
        #Masks for plotting
      
        mask = outcome_df.loc[(outcome_df["scenario"] == scenario)
                            & (outcome_df["nec_year"]==nec_year)
                            & (outcome_df[scenario_var]==True)].copy()

        #2023 plot
        g = mask[plot_cols].plot(kind="bar", stacked=True, color=color_input_list, ax=ax, legend=None,alpha=0.75)


        ### Data Labels ###
        for c in g.containers:
            # Optional: if the segment is small or 0, customize the labels
            labels = ['{:,.0%}'.format(v.get_height()) if v.get_height() > 0 else '' for v in c]
            # remove the labels parameter if it's not needed for customized labels
            g.bar_label(c, labels=labels, label_type='center', size=size_var - 6)


        ### Axis formatting ###

        #Y axis
        y_ticks = [y for y in np.arange(0, 1.2, 0.2)]
        y_tick_labels = ['{:,.0%}'.format(y) for y in y_ticks]
        ax.set_yticks(ticks=y_ticks, labels=y_tick_labels, fontsize=size_var - 4)


        ax.set_xticks(ticks=[0], labels=[""])

        #Title
        title_var = title_var_list[i]
        ax.set_title(title_var, size=size_var - 2)

    ##########################################################
    #Formatting legends and subplots
    ##########################################################
    axes[2,0].legend(bbox_to_anchor=(2.175, -0.1),
                     ncols=3,
                     columnspacing=0.25,
                     fontsize=size_var - 4)

    plt.subplots_adjust(wspace=0.25,hspace=0.4,bottom=0.15,top=0.94)
    
    #################################################################################
    # Writing file
    #################################################################################

    fig_name = f"panel_outcome_by_nec_version_L2_post_ochre_{suffix_var}.png"
    
    plt.savefig(os.path.join(FIGURE_DIR,fig_name))
    plt.close()

########################################################################################################################
#Solution shares
########################################################################################################################

def plot_least_cost_solution_shares(least_upfront_cost_solutions_df,
                                    least_lifecycle_cost_solutions_df,
                                    least_cost_suffix,
                                    nec_year):
    ###################################################################
    # Preparing the data
    ###################################################################
    # Tracking the cost metric
    least_upfront_cost_solutions_df["least_cost_var"] = "Upfront"
    least_lifecycle_cost_solutions_df["least_cost_var"] = "Lifecycle"

    # Concatenating least-upfront and least-lifecycle
    lc_df = pd.concat([least_upfront_cost_solutions_df,
                       least_lifecycle_cost_solutions_df])
    lc_df = lc_df.loc[lc_df["has_replacement"]==False].copy()
    #####################################################################
    #Lookups
    #####################################################################

   
    order_df = pd.read_excel(os.path.join(LOOKUP_DIR,"alt_tech_to_case_map.xlsx"),
                                 sheet_name="order_map",
                                 keep_default_na=False,
                                 na_values=["NA","",np.nan])
    outcome_dict = get_outcome_name_lookup()
    lc_df = lc_df.merge(order_df,on=["cat","var"], how="left")
    lc_df.sort_values(by=["cat","order"], ascending=[True,True], inplace=True)
    #####################################################################
    # Setting up the plot
    #####################################################################
    fig, axes = plt.subplots(nrows=2, ncols=4, figsize=(14,10))
    size_var = 8
    #Title names
    cat_dict = {"has_any_alt_tech":"Has any alternative\ntechnology",
                "space_heating_type":"Space heating",
                "envelope_type": "Has envelope upgrade",
                "water_heating_type":"Water heating",
                "clothes_drying_type":"Clothes drying",
                "cooking_type":"Cooking type",

                "nec_section":"NEC section",
                "detailed_panel_outcome":"Panel outcome"
            }
    color_palette_dict = {"has_any_alt_tech": [sn.color_palette('icefire')[-1],
                                               sn.color_palette('icefire')[0]
                                               ] ,
                          "space_heating_type":[sn.color_palette('icefire')[-1],
                                                sn.color_palette('icefire')[0],
                                                sn.color_palette('icefire')[1],
                                                sn.color_palette('icefire')[2]],
                          "envelope_type":[sn.color_palette('icefire')[-1],
                                                sn.color_palette('icefire')[0],
                                                sn.color_palette('icefire')[2]],
                        "water_heating_type":[sn.color_palette('icefire')[-1],
                                                sn.color_palette('icefire')[0],
                                                sn.color_palette('icefire')[1],
                                                sn.color_palette('icefire')[2]] ,
                        "clothes_drying_type":[sn.color_palette('icefire')[-1],
                                                sn.color_palette('icefire')[0],
                                                sn.color_palette('icefire')[2]] ,
                        "cooking_type":[sn.color_palette('icefire')[-1],
                                                sn.color_palette('icefire')[0],
                                                sn.color_palette('icefire')[2]],
                        "detailed_panel_outcome": sn.color_palette("Paired", n_colors=6),
                          "nec_section":[sn.color_palette('icefire')[-1],
                                                sn.color_palette('icefire')[0]]
                          }
    if least_cost_suffix == "mod_2":
        color_palette_dict["space_heating_type"] = [sn.color_palette('icefire')[-1],
                                                    sn.color_palette('icefire')[0],
                                                    # sn.color_palette('icefire')[1],
                                                    sn.color_palette('icefire')[2]]
        order_df = order_df.loc[~((order_df["cat"]=="space_heating_type")
                                & (order_df["var"] == "Electric\nresistance"))].copy()
    #Legend for each subplot
    legend_bbox_dict = {"has_any_alt_tech":[(0.75,-0.15), 1],
                        "space_heating_type":[(1.275,-0.15),2],
                        "envelope_type": [(0.85,-0.15),1],
                        "water_heating_type":[(1.25,-0.15),2],
                        "clothes_drying_type": [(1.1,-0.15),1],
                        "cooking_type": [(1.15,-0.15),1],
                        "nec_section": [(0.9,-0.15),1],
                        "detailed_panel_outcome": [(1.45,-0.15),2]
            }
    ####################################################################################################################
    #Creatings subplots
    ####################################################################################################################

    for i, ax in enumerate(axes.flat):

        #Down-selecting to each category of solutions
        subplot_cat = [x for x in cat_dict.keys()][i]
     
        mask = lc_df.loc[(lc_df["cat"] == subplot_cat) & (lc_df["has_replacement"]==False)]
        order_mask = order_df.loc[order_df["cat"]==subplot_cat].copy()
        order_mask.sort_values(by="order",ascending=True, inplace=True)

        mask["var"] = mask["var"].astype(str)

        if subplot_cat == "detailed_panel_outcome":
            mask["var"] = mask["var"].replace(outcome_dict)
            order_mask["var"] = order_mask["var"].replace(outcome_dict)

        mask_pivot = mask.pivot(index="least_cost_var",
                                columns="var",
                                values="share")

        #Sorting so that upfront costs come first
        plot_cols_ordered = order_mask["var"].to_list()
        mask_pivot.sort_index(ascending=False,inplace=True)

        #Setting color palette
        color_input = color_palette_dict[subplot_cat]

        #Plotting
        mask_pivot[plot_cols_ordered].plot(kind="bar",stacked=True, ax=ax, color=color_input)

        #####################################
        #Adding data labels
        ####################################

        for c in ax.containers:
            # Optional: if the segment is small or 0, customize the labels
            labels = ['{:,.0%}'.format(v.get_height()) if v.get_height() > 0 else '' for v in c]

            # remove the labels parameter if it's not needed for customized labels
            ax.bar_label(c, labels=labels, label_type="center", size=size_var+2)

        #####################################
        #Formatting axes, title, and lengend
        #####################################
        #X axis
        ax.set_xticks(ticks=[0,1],
                      labels=mask_pivot.index,
                      rotation=0,
                      size=size_var+6)

        ax.set_xlabel("")

        #Y axis
        y_tick_list = np.arange(0,1.25, 0.25)
        y_tick_labels = ['{:,.0%}'.format(y) for y in y_tick_list]
        ax.set_yticks(ticks=y_tick_list,
                      labels=y_tick_labels,
                      size=size_var+6)


        #Title
        ax.set_title(cat_dict[subplot_cat], size=size_var+6)

        #Legend
        cat_legend_details = legend_bbox_dict[subplot_cat]
        ax.legend(loc=0,
                  bbox_to_anchor=cat_legend_details[0],
                  ncols=cat_legend_details[1],
                  fontsize=size_var+4,
                  columnspacing=1.1,
                  facecolor="none",
                  # framealpha=0
                  )

    ###############################
    #Final formatting
    y_label = "Share of solutions\nto panel replacements\nin baseline scenario"
    axes[0,0].set_ylabel(ylabel=y_label,size=size_var+6)
    axes[1,0].set_ylabel("Share of solutions\nto panel replacements\nin baseline scenario",size=size_var+6)

    plt.subplots_adjust(hspace=0.8,
                        wspace=0.30,
                        top=0.925,
                        left=0.1,
                        bottom=0.2)
    #Saving
    plt.savefig(os.path.join(FIGURE_DIR,f"least_cost_strategies_{least_cost_suffix}_{nec_year}.png"),dpi=300)
    plt.close()
########################################################################################################################
#Maps
########################################################################################################################

def plot_state_map(input_df,plot_var,title,input_file_name):


    state_lat_lon_df = pd.read_excel(os.path.join(LOOKUP_DIR,"state_lat_lon_centers.xlsx"))

    #Adding lat lons
    input_df = input_df.merge(state_lat_lon_df,on="state",how="inner")

    small_states = ['DE', 'DC', 'RI', 'NH']
    df_large = input_df[~input_df['state'].isin(small_states)]
    df_small = input_df[input_df['state'].isin(small_states)]

    label_positions = {

        'NH': {'lat': 43.193852, 'lon': -68.0},

        'RI': {'lat': 41.580095, 'lon': -68.0},

        'DE': {'lat': 38.910832, 'lon': -70.0},

        'DC': {'lat': 37.0, 'lon': -70.0},
    }

    #Heat map
    fig = go.Figure(data=go.Choropleth(
        locations=input_df['state'],  # Spatial coordinates
        z=input_df[plot_var].astype(float),  # Data to be color-coded
        locationmode='USA-states',  # Set of locations
        colorscale='thermal',  # Choose a colorscale
        marker_line_color='darkgray',
        marker_line_width=0.5,
        zmin=0,
        zmax=1,
        colorbar = {"title":"Share of homes",
                    "tickformat":".0%"}

    ))
    fig.update_layout(autosize=False, width=2000, height=1000)

    #Labels for large states
    fig.add_trace(go.Scattergeo(
        locations=df_large['state'],
        locationmode='USA-states',
        lon=df_large['lon'],
        lat=df_large['lat'],
        text=[f"{int(100*value)}" for value in df_large[plot_var]],  # You can change this to df['value'] to show the number
        mode='markers+text',
        textfont=dict(
            family="sans serif",
            size=10,
            color="black"),
        textposition='middle center',  # Center the text on the marker
        marker=dict(  # Define the marker style
            symbol='circle',
            size=18,
            color='rgba(240, 240, 240, 0.8)',  # Light grey, slightly transparent
            line=dict(width=1, color='gray')),

        hoverinfo='none',  # Disable hover info for the labels to avoid clutter
        name=""  # Hides the trace name from the hover text
    ))
    fig.update_layout(autosize=False, width=2000, height=1000)

    # Prepare data for the small state lines and labels
    line_lons = []
    line_lats = []
    line_texts = []

    for state_code, pos in label_positions.items():
        state_data = df_small[df_small['state'] == state_code].iloc[0]
        state_data_formatted = f"{int(100*state_data[plot_var])}"
        # Add state center point (start of the line)
        line_lons.extend([state_data['lon'], pos['lon'], None])
        line_lats.extend([state_data['lat'], pos['lat'], None])
        # Add text label only at the end of the line
        line_texts.extend(['', f"{state_data_formatted}", None])

    # Add the trace for small state lines and labels
    fig.add_trace(go.Scattergeo(
        locationmode='USA-states',
        lon=line_lons, lat=line_lats,
        mode='lines+text',
        text=line_texts,
        textfont=dict(color="black", size=10),
        line=dict(width=1, color='gray'),
        hoverinfo='none', name=""
    ))
    fig.update_layout(autosize=False, width=2000, height=1000)
    fig.update_layout(
        # title_text=title,
        geo=dict(
            scope='usa',
            showlakes=False,  # Add lakes to the map
            lakecolor='rgb(85,173,240)',

        ),

    )


    # fig.show()
    output_file_name = f"{input_file_name}_by_{plot_var}.png"
  
    fig.write_image(os.path.join(FIGURE_DIR,output_file_name),scale=5)

########################################################################################################################
#Sensitivities
########################################################################################################################

def plot_cost_sensitivity_panel_outcome_delta_v2(lc_var):

    sensitivity_var_list = ["sensitivity_cost_lpe",
                        "sensitivity_cost_load_control",
                        "sensitivity_cost_space_mgmt",
                        "sensitivity_cost_panel_rplcmt",
                        "sensitivity_cost_smart_panel"
                        ]
    sensitivity_var_dict = {"panel_rplcmt":"Panel replacement",
                            "smart_panel": "Smart panel",
                            "load_control":"Capacity management",
                            "space_mgmt":"Space management",
                            "lpe": "Low-power equipment"

                           }
    panel_outcome_dict = {"no_action": "Keep existing\n(no management)",
                         "space_management_only": "Management\n(space only)",
                         "capacity_management_only": "Management\n(capacity only)",
                         "capacity_and_space_management": "Management\n(capacity and space)",
                         "smart_panel": "Smart panel",
                         "replacement": "Replacement",
                         }

    ####################################################################################################################
    #Create a single dataframe
    ####################################################################################################################
    sensitivity_df_list = []
    for sensitivity_var in sensitivity_var_list:

        data_dir = os.path.join(SUMMARY_TABLE_DIR,"nec_2023\L2\post_ochre","panel_outcome",lc_var)

        file_name = f"panel_outcome_by_{lc_var}_cost_sensitivity_factor.csv"

        sensitivity_df = pd.read_csv(os.path.join(data_dir,file_name))
        cost_type = sensitivity_var.split("sensitivity_cost_")[1]
        sensitivity_df["cost_type"] = cost_type
        sensitivity_mask = sensitivity_df.loc[sensitivity_df[lc_var]==True].copy()
        sensitivity_df_list.append(sensitivity_mask)


    combined_sensitivity_df = pd.concat(sensitivity_df_list)

    ####################################################################################################################
    #Calculate deltas
    ####################################################################################################################

    #Bringing shares down into a single columne
    sensitivity_melt = combined_sensitivity_df.melt(id_vars=["cost_type","cost_sensitivity_factor"],
                                                    value_vars=["no_action",
                                                                "space_management_only",
                                                                "capacity_management_only",
                                                                "capacity_and_space_management",
                                                                "replacement",
                                                                "smart_panel"],
                                                    value_name="share",
                                                    var_name="panel_outcome")

    sensitivity_pivot = sensitivity_melt.pivot_table(index=["cost_type", "panel_outcome"],
                                                            columns="cost_sensitivity_factor",
                                                            values="share")

    factor_cols = [x for x in sensitivity_pivot.columns]
    sensitivity_pivot["base"] = sensitivity_pivot[1]
    for col in factor_cols:
        sensitivity_pivot[col] = sensitivity_pivot[col] - sensitivity_pivot["base"]

    sensitivity_pivot.reset_index(drop=False,inplace=True)
    sensitivity_melt_for_plot = sensitivity_pivot.melt(id_vars=["cost_type","panel_outcome"],
                                                       value_vars=factor_cols,
                                                       value_name="delta",
                                                       var_name="cost_sensitivity_factor")

    sensitivity_melt_for_plot["cost_type"].replace(sensitivity_var_dict,inplace=True)
    sensitivity_melt_for_plot["panel_outcome"].replace(panel_outcome_dict,inplace=True)
    ####################################################################################################################
    #Plotting
    ####################################################################################################################

    g = sn.FacetGrid(data=sensitivity_melt_for_plot,
                     hue="panel_outcome",
                     hue_order=panel_outcome_dict.values(),
                     palette= sn.color_palette("Paired", n_colors=len(panel_outcome_dict.keys())),
                     col="cost_type",
                     col_wrap=3,
                     col_order=["Panel replacement",
                                "Smart panel",
                                "Capacity management",
                                "Space management",
                                "Low-power equipment"],
                     sharex=False,
                     sharey=False,
                     height=5,
                     aspect=1
                     # legend_out=True
                     )
    g.map(sn.lineplot,"cost_sensitivity_factor","delta")

    ###########################################################
    #Formatting
    ###########################################################
    x_ticks = [x for x in np.arange(0.5,1.75,0.25)]
    x_labels = ['{:,.0%}'.format(x) for x in x_ticks]
    y_ticks = [y for y in np.arange(-0.10,0.20,0.05)]
    y_labels = ['{:,.0%}'.format(y) for y in y_ticks]

    size_var = 16

    for ax in g.axes.flat:
        #X Axis
        ax.set_xticks(ticks=x_ticks)
        ax.set_xticklabels(labels=x_labels,size=size_var-2)
        ax.set_xlabel("Cost sensitivity factor",size=size_var)

        #Y Axis
        ax.set_yticks(ticks=y_ticks)
        ax.set_yticklabels(labels=y_labels,size=size_var-2)
        ax.set_ylabel("Change in share of projects\n"
                      "with panel outcome",size=size_var)

        ax.set_ylim(-0.10,0.15)

    plt.subplots_adjust(bottom=0.2,hspace=0.4,wspace=0.5,top=0.95,left=0.1,right=0.975)
    g.set_titles("{col_name} cost",size=size_var)

    ### Legend ###
    handles, labels = plt.gca().get_legend_handles_labels()
    # specify order of items in legend
    order = [1, 4, 0, 3, 2,5]

    # add legend to plot
    plt.legend()
    plt.legend(
            # [handles[idx] for idx in order], [labels[idx] for idx in order],
               bbox_to_anchor = (2.1,-.225),ncols=5,fontsize=size_var-2)

    os.makedirs(os.path.join(FIGURE_DIR,"cost_sensitivity"), exist_ok=True)
    os.makedirs(os.path.join(SUMMARY_TABLE_DIR,"cost_sensitivity"),exist_ok=True)

    plt.savefig(os.path.join(FIGURE_DIR,"cost_sensitivity",f"panel_outcome_cost_sensitivity_{lc_var}"))
    sensitivity_melt_for_plot.to_csv(os.path.join(SUMMARY_TABLE_DIR,"cost_sensitivity",f"cost_sensitivity_summary_{lc_var}.csv"))
    plt.close()

