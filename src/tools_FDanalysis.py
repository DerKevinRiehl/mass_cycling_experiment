"""
TITLE OF PAPAER
-------------------------------------------
Authors:        Shaimaa El-Baklish, Kevin Riehl
Organization:   ETH Zürich, Switzerland, IVT - Institute for Transportation Planning and Systems
Development:    2024
Submitted to:   JOURNAL
-------------------------------------------
"""

# #############################################################################
# IMPORTS
# #############################################################################
import sys
import logging
import numpy as np
import pandas as pd
import lmfit as lm
import matplotlib.pyplot as plt

from scipy.spatial.distance import squareform, pdist
from _log_config import logger
from _constants import CIRCLE_OUTER_RADIUS
from _constants import FILTERING_SAMPLING_FREQUENCY as FPS

# #############################################################################
# CONSTANTS
# #############################################################################
TTD_USE_POLAR = False
ENABLE_CLUSTERING_MAX_NEIGHBOR_DISTANCE = False

# #############################################################################
# FUNCTIONS
# #############################################################################
def compute_lane_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    """
    This function computes the lane cooridnates for a given trajectory dataframe.
    The following columns are added to the dataframe:
        - Polar_X_Int: The continual Polar_X [rad], i.e. does not restart every 2*pi.
        - Lane_X: The radial distance to bicycle [m].
        - Lane_Y_Outer: The longitudinal distance [m], based on outer circle radius.
        - Lane_Y: The longitudinal distance [m], based on actual radial distance of bicycle (i.e. Lane_X).
        - Distance_Travelled: The total distance travelled [m], i.e. includes both lateral and longitunal motions.

    Parameters
    ----------
    df : pd.DataFrame
        The bicycles' trajectories (includes polar coordinates).

    Returns
    -------
    df_mod : pd.DataFrame
        The bicycles' trajectories (includes lane coordinates).

    """
    df_mod = None
    unique_bikes = df["Vehicle_ID"].unique()
    for bike_id in unique_bikes:
        bike_df = df[df["Vehicle_ID"] == bike_id].copy()
        if not bike_df["Frame_ID"].is_monotonic_increasing:
            bike_df = bike_df.sort_values(by="Frame_ID", ascending=True)
        bike_df = bike_df.reset_index().drop(columns="index")
        bike_df["Polar_X_diff"] = bike_df["Polar_X"].diff()
        bike_df.loc[bike_df["Polar_X_diff"]<=-1e-03, "Polar_X_diff"] += 2*np.pi
        bike_df.loc[0, "Polar_X_diff"] = bike_df.loc[0, "Polar_X"]
        bike_df["Polar_X_Int"] = bike_df["Polar_X_diff"].cumsum()    
        bike_df["Lane_X"] = bike_df["Polar_Y"]
        bike_df["Lane_Y_Outer"] = bike_df["Polar_X"]*CIRCLE_OUTER_RADIUS
        
        bike_df["Cartesian_X_diff"] = bike_df["Cartesian_X"].diff()
        bike_df["Cartesian_Y_diff"] = bike_df["Cartesian_Y"].diff()
        bike_df["Cartesian_diff"] = np.sqrt(bike_df["Cartesian_X_diff"]**2 + bike_df["Cartesian_Y_diff"]**2)
        bike_df["Distance_Travelled"] = bike_df["Cartesian_diff"].cumsum()

        bike_df["Lane_Y"] = bike_df["Polar_X_diff"] * bike_df["Polar_Y"]
        bike_df["Lane_Y"] = bike_df["Lane_Y"].cumsum()
        
        bike_df = bike_df.drop(columns=["Polar_X_diff", "Cartesian_diff",
                                        "Cartesian_X_diff", "Cartesian_Y_diff"])
        if df_mod is None:
            df_mod = bike_df.copy()
        else:
            df_mod = pd.concat((df_mod, bike_df))
    
    df_mod = df_mod.sort_values(by=["Vehicle_ID", "Frame_ID"], ascending=True)
    df_mod = df_mod.reset_index().drop(columns="index")
    return df_mod


def cluster_bicycles(group_df: pd.DataFrame, cluster_size: int = 5, 
                     distance_mode: str = "Cartesian", init_mode: str = "tight") -> pd.DataFrame:
    """
    This function clusters the bicycles based on a distance metric and maximum cluster size.
    It is assumed that the minimum number of bicycles in a cluster is 2.
    The distance metrics are either "Cartesian" or "Polar".
    The initialization modes are:
        - "tight": select the bicycle whose sum of distances between itself and all olther bicycles is minimum.
        - "random": select a random bicycle.
        - "best": This mode returns the optimal clustering solution via brute force.

    Parameters
    ----------
    group_df : pd.DataFrame
        The bicycles' trajectories at a SINGLE FRAME.
    cluster_size : int, optional
        Maximum number of bicycles in a single cluster. The default is 5.
    distance_mode : str, optional
        The type of the distance metric used. The default is "Cartesian".
    init_mode : str, optional
        The initialization for clustering. The default is "tight".

    Returns
    -------
    group_df : pd.DataFrame
        The bicycles' trajectories at a SINGLE FRAME with a "Cluster_ID" column added.

    """
    theta_max = np.pi/3
    if distance_mode == "Cartesian":
        max_neighbor_distance = np.sqrt(2 - 2*np.cos(theta_max))*CIRCLE_OUTER_RADIUS
    elif distance_mode == "Polar":
        max_neighbor_distance = theta_max
    else:
        raise NotImplementedError()
    
    num_vehicles = group_df["Vehicle_ID"].nunique()
    rem = num_vehicles%cluster_size
    num_clusters = int(np.ceil(num_vehicles/cluster_size))
    clusters_size = -1*np.ones(shape=(num_clusters,), dtype=np.int8)
    if rem == 0:
        clusters_size[:] = int(num_vehicles/num_clusters)
    elif rem > 1:
        clusters_size[:-1] = cluster_size
        clusters_size[-1] = rem
    else:
        if num_clusters > 2:
            clusters_size[:-2] = cluster_size
        clusters_size[-2] = cluster_size - 1
        clusters_size[-1] = rem + 1
    # get distance matrix to partition into clusters
    if distance_mode == "Cartesian":
        dist_df = pd.DataFrame(
            squareform(pdist(group_df[["Cartesian_X", "Cartesian_Y"]])), 
            columns=group_df["Vehicle_ID"].unique(), index=group_df["Vehicle_ID"].unique()
        )
    elif distance_mode == "Polar":
        group_df["Polar_X_Quad"] = group_df["Polar_X"].apply(lambda x: x if x <= np.pi else x-2*np.pi)
        coords = np.stack(
            [group_df["Polar_X_Quad"].to_numpy(), np.zeros(shape=(num_vehicles,))], 
            axis=-1
        )
        dist_df = pd.DataFrame(
            squareform(pdist(coords)), 
            columns=group_df["Vehicle_ID"].unique(), index=group_df["Vehicle_ID"].unique()
        )
        #print(dist_df)
    else:
        raise NotImplementedError()
    
    group_df["Cluster_ID"] = pd.NA
    if init_mode == "tight":
        # get bike_id with least distances (i.e. tightest cluster)
        bike_id = dist_df.sum().idxmin()
    elif init_mode == "random":
        bike_id = np.random.choice(group_df["Vehicle_ID"].unique(), 1)[0]
    elif init_mode == "best":
        unique_bikes = group_df["Vehicle_ID"].unique()
        res, best_start_bike, best_total_dist = {}, unique_bikes[0], dist_df.sum().max()
        for start_bike_id in unique_bikes:
            res[start_bike_id] = {
                "Clusters_IDs": [], "Clusters_Dist": []
            }
            bike_id = start_bike_id
            tmp_dist_df = dist_df.copy()
            for s in clusters_size:
                # determine its neighborhood based on the cluster size
                cluster_ids = tmp_dist_df[bike_id].nsmallest(s).index.tolist()
                res[start_bike_id]["Clusters_IDs"].append(cluster_ids)
                res[start_bike_id]["Clusters_Dist"].append(tmp_dist_df.loc[bike_id, cluster_ids].sum())
                # remove these bicycles from the distance matrix
                tmp_dist_df = tmp_dist_df.drop(index=cluster_ids).drop(columns=cluster_ids)
                if tmp_dist_df.empty:
                    break
                bike_id = tmp_dist_df.sum().idxmin()
            if np.sum(res[start_bike_id]["Clusters_Dist"]) <= best_total_dist:
                best_start_bike = start_bike_id
                best_total_dist = np.sum(res[start_bike_id]["Clusters_Dist"])
        for i in range(num_clusters):
            group_df.loc[group_df["Vehicle_ID"].isin(res[best_start_bike]["Clusters_IDs"][i]), "Cluster_ID"] = i+1
        return group_df
    else:
        raise NotImplementedError()
    # print(bike_id)
    # print(dist_df[bike_id].sort_values())
    cluster_counter = 1
    for i in range(len(clusters_size)):
        s = clusters_size[i]
        # determine its neighborhood based on the cluster size
        neigh_dist_df = dist_df[bike_id].nsmallest(s)
        if not ENABLE_CLUSTERING_MAX_NEIGHBOR_DISTANCE or i == len(clusters_size)-1:
            cluster_ids = neigh_dist_df.index.tolist()
        else:
            filter_neigh_dist_df = neigh_dist_df <= max_neighbor_distance
            cluster_ids = filter_neigh_dist_df.loc[filter_neigh_dist_df == True].index.tolist()
        
        rem = max(0, s - len(cluster_ids))
        if ENABLE_CLUSTERING_MAX_NEIGHBOR_DISTANCE and rem > 0:
            clusters_size[i] = len(cluster_ids)
            for j in range(i+1, len(clusters_size)):
                prev_s = clusters_size[j]
                clusters_size[j] = min(cluster_size, prev_s + rem)
                rem = max(0, prev_s - clusters_size[j])
                if rem == 0:
                    break
            if rem > 0:
                print(clusters_size, rem)
                clusters_size = np.concatenate((clusters_size, [rem]))
                print(clusters_size)
                sys.exit(1)
            # sys.exit(1)
        
        group_df.loc[group_df["Vehicle_ID"].isin(cluster_ids), "Cluster_ID"] = cluster_counter
        # remove these bicycles from the distance matrix
        dist_df = dist_df.drop(index=cluster_ids).drop(columns=cluster_ids)
        if dist_df.empty:
            break
        bike_id = dist_df.sum().idxmin()
        cluster_counter += 1
    return group_df


def compute_pseudo_states_ssd(df: pd.DataFrame, num_sectors: int = 5, 
                              dt: float = 4.0, lane_width: float = 1.0) -> pd.DataFrame:
    """
    This function computes the pseudo-traffic states using a static spatial discretization;
    where the circular track is split into sectors and Eddie's generalized defintions are applied.

    Parameters
    ----------
    df : pd.DataFrame
        The bicycles' trajectories (includes lane coordinates).
    num_sectors : int, optional
        The number of sectors into which the circular track is split. The default is 5.
    dt : float, optional
        The temporal discretization in seconds. The default is 4.0.
    lane_width : float, optional
        The radial cut [m], to define the lane width in which the bicycles are in. The default is 1.0.

    Returns
    -------
    ts_df : pd.DataFrame
        The pseudo-traffic states computed.

    """
    subdf = df.copy()
    subdf = subdf.sort_values(by=['Vehicle_ID', 'Frame_ID'], ascending=True)
    subdf = subdf.reset_index().drop(columns='index')
    subdf = subdf[subdf["Lane_X"] >= CIRCLE_OUTER_RADIUS-lane_width]
    subdf['Time_Bin'] = pd.cut(x=subdf['Global_Time'], bins=np.arange(0, df['Global_Time'].max(), dt))
    subdf['LaneY_Bin'] = pd.cut(x=subdf['Lane_Y_Outer'], bins=np.linspace(0, 2*np.pi*CIRCLE_OUTER_RADIUS, num_sectors+1))
    grouped = subdf.groupby(by=["Time_Bin", "LaneY_Bin", "Vehicle_ID"], observed=False)
    ttt_res, ttd_res, vehID_res = {}, {}, {}
    for (time_bin, laneY_bin, veh_id), group_df in grouped:
        if len(group_df) <= 1: 
            continue
        if time_bin not in ttt_res.keys():
            ttt_res[time_bin], ttd_res[time_bin] = {}, {}
            vehID_res[time_bin] = {}
            ttt_res[time_bin][laneY_bin], ttd_res[time_bin][laneY_bin] = 0, 0
            vehID_res[time_bin][laneY_bin] = []
        elif laneY_bin not in ttt_res[time_bin].keys():
            ttt_res[time_bin][laneY_bin], ttd_res[time_bin][laneY_bin] = 0, 0
            vehID_res[time_bin][laneY_bin] = []
        ttt_res[time_bin][laneY_bin] += (group_df["Global_Time"].max() - group_df["Global_Time"].min())
        if TTD_USE_POLAR:
            ttd_res[time_bin][laneY_bin] += (group_df["Polar_X_Int"].max() - group_df["Polar_X_Int"].min())*group_df["Polar_Y"].mean()
        else:
            ttd_res[time_bin][laneY_bin] += (group_df["Distance_Travelled"].max() - group_df["Distance_Travelled"].min())
        vehID_res[time_bin][laneY_bin].append(veh_id)
    ts_df = {
        "Global_Time_Bin": [], "LaneY_Bin": [], "Vehicle_IDs": [], 
        "TTT": [], "TTD": []
    }
    for time_bin in ttt_res.keys():
        for laneY_bin in ttt_res[time_bin].keys():
            ts_df["Global_Time_Bin"].append(time_bin)
            ts_df["LaneY_Bin"].append(laneY_bin)
            ts_df["Vehicle_IDs"].append(vehID_res[time_bin][laneY_bin])
            ts_df["TTT"].append(ttt_res[time_bin][laneY_bin])
            ts_df["TTD"].append(ttd_res[time_bin][laneY_bin])
    ts_df = pd.DataFrame(ts_df)
    ts_df["Num_Bicycles"] = ts_df["Vehicle_IDs"].apply(lambda x: len(x))
    ts_df["Speed"] = (ts_df["TTD"]/1000.0) / (ts_df["TTT"]/3600.0)
    area = (2*np.pi/num_sectors)*(CIRCLE_OUTER_RADIUS-0.5*lane_width)/1000.0 * dt/3600.0
    ts_df["Density"] = (ts_df["TTT"]/3600.0) / area
    ts_df["Flow"] = (ts_df["TTD"]/1000.0) / area
    return ts_df


def compute_pseudo_states_pfd(df: pd.DataFrame, cluster_size: int = 8, lane_width: float = 1.0,
                              cluster_distance_mode: str = "Polar", 
                              cluster_init_mode: str = "best") -> pd.DataFrame:
    """
    This function computes the pseudo-traffic states using a dynamic spatial discretization 
    (i.e. similar to PFD method); where the bicycles are clustered at each timestep and 
    Eddie's generalized definitions are applied.

    Parameters
    ----------
    df : pd.DataFrame
        The bicycles' trajectories (includes lane coordinates).
    cluster_size : int, optional
        The maximum number of bicycles in a cluster. The default is 8.
    lane_width : float, optional
        The radial cut [m], to define the lane width in which the bicycles are in. The default is 1.0.
    cluster_distance_mode: str, optional
        The distance metric used for clustering. The default is "Polar".
    cluster_init_mode: str, optional
        The initialization mode used for clustering. The default is "best".
    
    Returns
    -------
    pfd_res : TYPE
        The pseudo-traffic states computed.

    """
    subdf = df.copy()
    subdf = subdf.sort_values(by=['Vehicle_ID', 'Frame_ID'], ascending=True)
    subdf = subdf.reset_index().drop(columns='index')
    subdf[['Next_Lane_Y', 'Next_Polar_X_Int', 'Next_Polar_Y']] = subdf.groupby('Vehicle_ID')[['Lane_Y', 'Polar_X_Int', 'Polar_Y']].shift(-1)
    subdf = subdf.drop(subdf[subdf["Frame_ID"]==subdf["Frame_ID"].max()].index)
    subdf = subdf.dropna()
    subdf = subdf[subdf["Lane_X"] >= CIRCLE_OUTER_RADIUS-lane_width]
    
    avg_bike_length = 1.8 # m 
    grouped = subdf.groupby(by='Global_Time', observed=False)
    pfd_res = {
        "Global_Time": [], "Vehicle_IDs": [], 
        "Density": [], "Flow": [], "Speed": []
    }
    for time, group_df in grouped:        
        num_vehicles = group_df["Vehicle_ID"].nunique()
        if num_vehicles <= 1:
            continue
        if num_vehicles > cluster_size:
            group_df = cluster_bicycles(group_df, cluster_size, cluster_distance_mode, cluster_init_mode)
            unique_clusters = group_df["Cluster_ID"].unique()
            for c in unique_clusters:                
                # make PFD calculations for this cluster
                sub_group_df = group_df[group_df["Cluster_ID"] == c]
                ttt = (len(sub_group_df)-1) / FPS / 3600.0 # second to hour
                if TTD_USE_POLAR:
                    ttd = np.sum(sub_group_df["Next_Polar_X_Int"]*sub_group_df["Next_Polar_Y"].mean() - sub_group_df["Polar_X_Int"]*sub_group_df["Polar_Y"].mean()) / 1000.0 # meter to km
                else:
                    ttd = np.sum(sub_group_df["Next_Lane_Y"] - sub_group_df["Lane_Y"]) / 1000.0 # meter to km
                
                #cluster_length = (sub_group_df["Polar_X_Int"].max() - sub_group_df["Polar_X_Int"].min()) * sub_group_df["Polar_Y"].mean() / 1000.0 # m to km
                #next_cluster_length = (sub_group_df["Next_Polar_X_Int"].max() - sub_group_df["Next_Polar_X_Int"].min()) * sub_group_df["Next_Polar_Y"].mean() / 1000.0 # m to km
                
                cluster_length = (sub_group_df["Polar_X_Int"].max() - sub_group_df["Polar_X_Int"].min()) * (CIRCLE_OUTER_RADIUS-0.5*lane_width) / 1000.0 # m to km
                next_cluster_length = (sub_group_df["Next_Polar_X_Int"].max() - sub_group_df["Next_Polar_X_Int"].min()) * (CIRCLE_OUTER_RADIUS-0.5*lane_width) / 1000.0 # m to km
                
                area = 0.5*(1/FPS/3600)*(cluster_length+next_cluster_length+2*avg_bike_length/1000.0) # km.hr
                k = ttt/area # bic/km
                q = ttd/area # bic/hr
                v = q/k # km/hr
                #print(f"{k:.2f} bic/km, {q:.2f} bic/hr, {v:.2f} km/hr")
                pfd_res["Global_Time"].append(time)
                pfd_res["Vehicle_IDs"].append(sub_group_df["Vehicle_ID"].to_list())
                pfd_res["Density"].append(k)
                pfd_res["Flow"].append(q)
                pfd_res["Speed"].append(v)
        else:
            ttt = (num_vehicles-1) / FPS / 3600.0 # second to hour
            if TTD_USE_POLAR:
                ttd = np.sum(group_df["Next_Polar_X_Int"]*group_df["Next_Polar_Y"].mean() - group_df["Polar_X_Int"]*group_df["Polar_Y"].mean()) / 1000.0 # meter to km
            else:
                ttd = np.sum(group_df["Next_Lane_Y"] - group_df["Lane_Y"]) / 1000.0 # meter to km
            
            #cluster_length = (group_df["Polar_X_Int"].max() - group_df["Polar_X_Int"].min()) * group_df["Polar_Y"].mean() / 1000.0 # m to km
            #next_cluster_length = (group_df["Next_Polar_X_Int"].max() - group_df["Next_Polar_X_Int"].min()) * group_df["Next_Polar_Y"].mean() / 1000.0 # m to km
            
            cluster_length = (group_df["Polar_X_Int"].max() - group_df["Polar_X_Int"].min()) * (CIRCLE_OUTER_RADIUS-0.5*lane_width) / 1000.0 # m to km
            next_cluster_length = (group_df["Next_Polar_X_Int"].max() - group_df["Next_Polar_X_Int"].min()) * (CIRCLE_OUTER_RADIUS-0.5*lane_width) / 1000.0 # m to km
            
            area = 0.5*(1/FPS/3600)*(cluster_length+next_cluster_length+2*avg_bike_length/1000.0) # km.hr
            k = ttt/area # bic/km
            q = ttd/area # bic/hr
            v = q/k # km/hr
            #print(f"{k:.2f} bic/km, {q:.2f} bic/hr, {v:.2f} km/hr")
            pfd_res["Global_Time"].append(time)
            pfd_res["Vehicle_IDs"].append(group_df["Vehicle_ID"].unique())
            pfd_res["Density"].append(k)
            pfd_res["Flow"].append(q)
            pfd_res["Speed"].append(v)
    
    pfd_res = pd.DataFrame(pfd_res)
    return pfd_res


def aggregate_fd(ts_df: pd.DataFrame, max_density: float, bin_width: float, 
                  min_observations: int = 10, FD_form: str = "ExpFD", 
                  loss_fn: str = "NRMSE", show_pseudo_states: bool = True, log_results: bool = False):
    """
    This function aggregates the pseudo-traffic states within a given density
    bin width and calibrates a functional form to the aggregated states. 
    The resulting FDs (k-q and k-v) are plotted.

    Parameters
    ----------
    ts_df : pd.DataFrame
        The pseudo-traffic states dataframe.
    max_density : float
        Maximum density in bic/km to generate the density bins.
    bin_width : float
        The density bin width in bic/km to generate the density bins..
    min_observations : int, optional
        The minimum number of observation in a single bin for aggregation. The default is 10.
    FD_form : str, optional
        The functional form of the FD to calibrate. The default is "ExpFD".
    loss_fn : str, optional
        The loss function to calibrate the FD functional form, either "NRMSE" or "HuberLoss". The default is "NRMSE".

    Returns
    -------
    None.

    """
    ts_df['Density_Bin'] = pd.cut(x=ts_df['Density'], bins=np.arange(0, max_density, bin_width))
    agg_df = ts_df.groupby(["Density_Bin"], observed=False).agg({
        "Density": "mean", 
        "Flow": "mean",
        "Speed": "mean",
        "Density_Bin": "count"
    })
    agg_df = agg_df.rename(
        columns={"Density_Bin": "Num_Observations"}
    )
    agg_df = agg_df.dropna()
    if log_results:
        logger.info(
            f"""Num_Observations Statistics: 
                Min = {agg_df['Num_Observations'].min()}, Max = {agg_df['Num_Observations'].max()}, 
                Mean = {agg_df['Num_Observations'].mean():.1f}, Median = {agg_df['Num_Observations'].median()}"""
        )
    else:
        print(agg_df["Num_Observations"].min(), agg_df["Num_Observations"].max())
        print(agg_df["Num_Observations"].mean(), agg_df["Num_Observations"].median())
    # re-calibrate min_observations
    if agg_df["Num_Observations"].median() > min_observations:
        if log_results:
            logger.info(f"Too high observations for min_observations = {min_observations}. Reset min_observations = {int(agg_df['Num_Observations'].median())}.")
        else:
            print(f"Reset min_observations from {min_observations} to {int(agg_df['Num_Observations'].median())}.")
        min_observations = int(agg_df["Num_Observations"].mean())
    # add check for number of observations
    if agg_df["Num_Observations"].max() <= min_observations:
        if log_results:
            logger.warning(f"Too low observations for min_observations = {min_observations}. Reset min_observations = {int(agg_df['Num_Observations'].mean())}.")
        else:
            print(f"Reset min_observations from {min_observations} to {int(agg_df['Num_Observations'].mean())}.")
        min_observations = int(agg_df["Num_Observations"].mean())
    
    agg_df = agg_df[agg_df["Num_Observations"] >= min_observations]
    
    res = _calibrate_FD(
        Ks=agg_df["Density"].to_numpy().astype(np.float32), 
        Qs=agg_df["Flow"].to_numpy().astype(np.float32), 
        Vs=agg_df["Speed"].to_numpy().astype(np.float32),
        FD_form=FD_form, loss_fn=loss_fn, log_results=log_results
    )
    k_FD, q_FD, v_FD = res[0], res[1], res[2]
        
    fig, axs = plt.subplots(1, 2, figsize=(8, 4))
    if show_pseudo_states:
        axs[0].scatter(ts_df["Density"], ts_df["Flow"], label="Pseudo-States", alpha=0.1)
    axs[0].scatter(agg_df["Density"], agg_df["Flow"], label="Aggregated")
    axs[0].plot(k_FD, q_FD, label="k-q FD", linestyle="dashed", color="black")
    axs[0].legend(loc='upper right')
    axs[0].set_xlabel("Density [bic/km/m]")
    axs[0].set_ylabel("Flow [bic/h/m]")
    #axs[0].set_ylim([0, np.amax(q_FD)+500])
    axs[0].set_ylim([0, 2500])
    axs[0].set_xlim([0, 220])
    if show_pseudo_states:
        axs[1].scatter(ts_df["Density"], ts_df["Speed"], label="Pseudo-States", alpha=0.1)
    axs[1].scatter(agg_df["Density"], agg_df["Speed"], label="Aggregated")
    axs[1].plot(k_FD, v_FD, label="k-v FD", linestyle="dashed", color="black")
    axs[1].legend(loc='upper right')
    axs[1].set_xlabel("Density [bic/km/m]")
    axs[1].set_ylabel("Speed [km/h]")
    #axs[1].set_ylim([0, np.amax(v_FD)+10])
    axs[1].set_ylim([0, 20])
    axs[0].set_xlim([0, 220])
    return fig


def _expFD(Ks, vf, alpha, k_crit):
    V_pred = vf * np.exp(-np.power(Ks/k_crit, alpha)/alpha)
    Q_pred = Ks * V_pred
    return V_pred, Q_pred


def _WuFD(Ks, vf, v_crit, delta, k_crit, k_jam, w):
    V_pred = np.maximum(0, vf - (vf-v_crit)*np.power(Ks/k_crit, delta))
    # V_pred = vf - (vf-v_crit)*np.power(Ks/k_crit, delta)
    Q_pred = Ks * V_pred
    Q_pred[Ks > k_crit] = w*(Ks[Ks > k_crit] - k_jam)
    V_pred[Ks > k_crit] = Q_pred[Ks > k_crit] / Ks[Ks > k_crit]
    return V_pred, Q_pred


def _calibrate_FD(Ks, Qs, Vs, FD_form = "ExpFD", loss_fn = "NRMSE", log_results=False):
    if FD_form == "ExpFD":
        params = lm.create_params(
            vf = {'value': 2, 'min': 1e-05, 'max': 20},
            alpha = {'value': 5, 'min': 1e-05, 'max': 50},
            k_crit = {'value': 100, 'min': 1e-05, 'max': 120}
        )
    elif FD_form == "WuFD":
        params = lm.create_params(
            vf = {'value': 2, 'min': 1e-05, 'max': 20},
            delta = {'value': 0.5, 'min': 1e-05, 'max': 10},
            k_crit = {'value': 100, 'min': 10.0, 'max': 120},
            v_crit = {'value': 2, 'min': 1e-05, 'max': 20},
            k_jam = {'value': 350, 'min': 50, 'max': 200},
            w = {'value': -2, 'min': -20, 'max': -1e-05}
        )
    else:
        raise NotImplementedError()
    if loss_fn == "NRMSE":
        res = lm.minimize(_nrmse, params, args=(Ks, Qs, Vs, FD_form), method='differential_evolution')
    elif loss_fn == "HuberLoss":
        res = lm.minimize(_huberLoss, params, args=(Ks, Qs, Vs, FD_form), method='differential_evolution')
    else:
        raise NotImplementedError()
    if log_results:
        logger.info(
            f"""FD calibration. 
            Loss function: {loss_fn}. FD functional form: {FD_form}.
            Results: {lm.fit_report(res.params)}""")
    else:
        print(lm.fit_report(res.params))
    if FD_form == "ExpFD":
        vf, alpha = res.params['vf'].value, res.params['alpha'].value
        k_crit = res.params['k_crit'].value
        K_test = np.linspace(0, 2*k_crit, 200)
        V_pred, Q_pred = _expFD(K_test, vf, alpha, k_crit)
        return K_test, Q_pred, V_pred, vf, alpha, k_crit
    elif FD_form == "WuFD":
        vf, delta = res.params['vf'].value, res.params['delta'].value
        k_crit, v_crit = res.params['k_crit'].value, res.params['v_crit'].value
        k_jam, w = res.params['k_jam'].value, res.params['w'].value
        if log_results:
            logger.info(f"q_discharge = {-w*(k_jam - k_crit):.4f} bic/h/m")
        else:
            print(f"q_discharge = {-w*(k_jam - k_crit):.4f} bic/h/m")
        K_test = np.linspace(0, k_jam, 200)
        #K_test = np.linspace(0, 2*k_crit, 200)
        V_pred, Q_pred = _WuFD(K_test, vf, v_crit, delta, k_crit, k_jam, w)
        return K_test, Q_pred, V_pred, vf, v_crit, delta, k_crit, k_jam, w
    else:
        raise NotImplementedError()


def _nrmse(params, Ks, Qs, Vs, FD_form):
    if FD_form == "ExpFD":
        vf, alpha = params['vf'], params['alpha']
        k_crit = params['k_crit']
        V_pred, Q_pred = _expFD(Ks, vf, alpha, k_crit)
    elif FD_form == "WuFD":
        vf, delta = params['vf'], params['delta']
        k_crit, v_crit = params['k_crit'], params['v_crit']
        k_jam, w = params['k_jam'], params['w']
        V_pred, Q_pred = _WuFD(Ks, vf, v_crit, delta, k_crit, k_jam, w)
    else:
        raise NotImplementedError()
    rmse_Q = np.sqrt(np.mean(np.square(Q_pred - Qs)))
    rmse_V = np.sqrt(np.mean(np.square(V_pred - Vs)))
    obj = rmse_Q/np.mean(Qs) + rmse_V/np.mean(Vs)
    return obj


def _huberLoss(params, Ks, Qs, Vs, FD_mode, deltaH_Q=10.0, deltaH_V=1.0):
    if FD_mode == "ExpFD":
        vf, alpha = params['vf'], params['alpha']
        k_crit = params['k_crit']
        V_pred, Q_pred = _expFD(Ks, vf, alpha, k_crit)
    elif FD_mode == "WuFD":
        vf, delta = params['vf'], params['delta']
        k_crit, v_crit = params['k_crit'], params['v_crit']
        k_jam, w = params['k_jam'], params['w']
        V_pred, Q_pred = _WuFD(Ks, vf, v_crit, delta, k_crit, k_jam, w)
    else:
        raise NotImplementedError()
    
    abs_diff_Q = np.abs(Q_pred - Qs)
    loss_Q = deltaH_Q * (abs_diff_Q - 0.5*deltaH_Q)
    loss_Q[abs_diff_Q <= deltaH_Q] = 0.5*np.square(abs_diff_Q[abs_diff_Q <= deltaH_Q])
    
    abs_diff_V = np.abs(V_pred - Vs)
    loss_V = deltaH_V * (abs_diff_V - 0.5*deltaH_V)
    loss_V[abs_diff_V <= deltaH_V] = 0.5*np.square(abs_diff_V[abs_diff_V <= deltaH_V])
    
    obj = np.sum(loss_Q)/np.mean(Qs) + np.sum(loss_V)/np.mean(Vs)
    return obj


def determine_leader(df, polarX_min_threshold: float = 5*np.pi/180, polarX_max_threshold: float = 60*np.pi/180, 
                     polarY_threshold: float = 0.4, max_lane_width: float = 3.75):
    df[["Preceding", "Space_Hdwy", "Time_Hdwy"]] = pd.NA
    grouped = df.groupby(by=['Global_Time'])
    for (t,), group_df in grouped:
        group_df = group_df.sort_values(by='Lane_Y_Outer').reset_index()
        group_df["Polar_X_Quad"] = group_df["Polar_X"].apply(lambda x: x if x <= np.pi else x-2*np.pi)
        for idx, row in group_df.iterrows():
            prec_idx = (idx+1)%len(group_df)
            polarY_diff = abs(group_df.loc[prec_idx, "Polar_Y"] - group_df.loc[idx, "Polar_Y"])
            polarX_diff = abs(group_df.loc[prec_idx, "Polar_X_Quad"] - group_df.loc[idx, "Polar_X_Quad"])
            
            if polarX_diff < polarX_min_threshold:
                prec_idx = (idx+2)%len(group_df)
                polarY_diff = abs(group_df.loc[prec_idx, "Polar_Y"] - group_df.loc[idx, "Polar_Y"])
                polarX_diff = abs(group_df.loc[prec_idx, "Polar_X_Quad"] - group_df.loc[idx, "Polar_X_Quad"])
                        
            if polarY_diff > polarY_threshold:
                polarX_diff2 = abs(group_df.loc[(prec_idx+1)%len(group_df), "Polar_X_Quad"] - group_df.loc[idx, "Polar_X_Quad"])
                polarY_diff2 = abs(group_df.loc[(prec_idx+1)%len(group_df), "Polar_Y"] - group_df.loc[idx, "Polar_Y"])
                if polarY_diff2 <= polarY_threshold and polarX_diff2 <= polarX_max_threshold:
                    prec_idx = (prec_idx+1)%len(group_df)
                    polarX_diff = polarX_diff2
                    polarY_diff = polarY_diff2
                elif polarX_diff2 <= polarX_max_threshold:
                    dist = polarY_diff/max_lane_width + 2*polarX_diff/np.pi
                    dist2 = polarY_diff2/max_lane_width + 2*polarX_diff2/np.pi
                    if dist2 < dist:
                        prec_idx = (prec_idx+1)%len(group_df)
                        polarX_diff = polarX_diff2
                        polarY_diff = polarY_diff2
            
            group_df.loc[idx, "Preceding"] = group_df.loc[prec_idx, "Vehicle_ID"]
            space_hdwy = (group_df.loc[prec_idx, "Polar_X"] - group_df.loc[idx, "Polar_X"]) * 0.5 * (group_df.loc[prec_idx, "Polar_Y"] + group_df.loc[idx, "Polar_Y"])
            if idx == len(group_df)-1:
                space_hdwy = (group_df.loc[prec_idx, "Polar_X"] + 2*np.pi - group_df.loc[idx, "Polar_X"]) * 0.5 * (group_df.loc[prec_idx, "Polar_Y"] + group_df.loc[idx, "Polar_Y"])
            time_hdwy = space_hdwy / group_df.loc[idx, "v_Vel"]
            df.loc[row['index'], "Preceding"] = group_df.loc[idx, "Preceding"]
            df.loc[row['index'], "Space_Hdwy"] = space_hdwy
            df.loc[row['index'], "Time_Hdwy"] = time_hdwy
    return df


def determine_leader_hoogendoorn(df: pd.DataFrame, bicycle_width: float = 0.64, tol: float = 1e-02, skip_frames: int = 1*25):
    """
    This method determines leader-follower pairs according to Hoogendoorn and Daamen (2016).
    However, it needs history to determine such pairs.
    
    Parameters
    ----------
    df : pd.DataFrame
        DESCRIPTION.
    bicycle_width : float, optional
        DESCRIPTION. The default is 0.64.
    tol : float, optional
        DESCRIPTION. The default is 1e-02.

    Returns
    -------
    df : TYPE
        DESCRIPTION.

    """
    df[["Preceding", "Space_Hdwy", "Time_Hdwy", "Time_Hdwy_2"]] = pd.NA
    for idx, row in df.iterrows():
        bike_id = row['Vehicle_ID']
        ti = row['Global_Time']
        yi, xi = row['Polar_Y'], row['Polar_X']
        subdf = df[(df['Vehicle_ID'] != bike_id) & (df['Global_Time'] < ti)
                   & (abs(df['Polar_Y'] - yi) <= 0.5*bicycle_width)
                   & (abs(df['Polar_X'] - xi) <= tol)].copy()
        if subdf.empty:
            continue
        if len(subdf) == 1:
            prec_bike_id = subdf['Vehicle_ID'].iloc[0]
            tj = subdf['Global_Time'].iloc[0]
        # elif len(subdf['Vehicle_ID'].unique()) == 1:
        #     prec_bike_id = subdf['Vehicle_ID'].iloc[0]
        #     subdf['abs_diff_Polar_X'] = abs(subdf['Polar_X'] - xi)
        #     min_idx = subdf['abs_diff_Polar_X'].idxmin()
        #     tj = subdf.loc[min_idx, 'Global_Time']
        else:
            subdf['abs_diff_Polar_X'] = abs(subdf['Polar_X'] - xi)
            min_idx = subdf['abs_diff_Polar_X'].idxmin()
            prec_bike_id = subdf.loc[min_idx, 'Vehicle_ID']
            tj = subdf.loc[min_idx, 'Global_Time']
            # subdf['abs_diff_Polar_X'] = abs(subdf['Polar_X'] - xi)
            # print(bike_id)
            # print(ti, row['Frame_ID'])
            # print(yi, xi)
            # print(subdf[['Vehicle_ID', 'Global_Time', 'Polar_X', 'Polar_Y','abs_diff_Polar_X']])
            # sys.exit(1)
        df.loc[idx, 'Preceding'] = prec_bike_id
        df.loc[idx, 'Time_Hdwy_2'] = ti - tj
        prec_bike_df = df[(df['Vehicle_ID'] == prec_bike_id) & (df['Global_Time'] == ti)].copy()
        angle_hdwy = prec_bike_df['Polar_X'].iloc[0] - xi
        if angle_hdwy <= 0:
            angle_hdwy = angle_hdwy + 2*np.pi
        df.loc[idx, 'Space_Hdwy'] = angle_hdwy * 0.5 * (yi + prec_bike_df['Polar_Y'].iloc[0])
        df.loc[idx, 'Time_Hdwy'] = df.loc[idx, 'Space_Hdwy'] / df.loc[idx, "v_Vel"]
    return df


def compute_pseudo_states_pfd_N2(df, lane_width):  
    subdf = df.copy()
    subdf = determine_leader(subdf)
    subdf = subdf.sort_values(by=['Vehicle_ID', 'Frame_ID'], ascending=True)
    subdf = subdf.reset_index().drop(columns='index')
    subdf[['Next_Lane_Y', 'Next_Polar_X_Int', 'Next_Polar_Y', 'Next_Space_Hdwy']] = subdf.groupby('Vehicle_ID')[['Lane_Y', 'Polar_X_Int', 'Polar_Y', 'Space_Hdwy']].shift(-1)
    subdf = subdf.drop(subdf[subdf["Frame_ID"]==subdf["Frame_ID"].max()].index)
    subdf = subdf.dropna()
    subdf = subdf[subdf["Lane_X"] >= CIRCLE_OUTER_RADIUS-lane_width]
    
    num_vehicles = 2
    avg_bike_length = 1.8 # m 
    grouped = subdf[["Global_Time", "Vehicle_ID", "Preceding", "Lane_Y", "Next_Lane_Y", "Polar_X_Int", "Next_Polar_X_Int", "Polar_Y", "Next_Polar_Y", "Space_Hdwy", "Next_Space_Hdwy"]].copy()
    grouped["TTT"] =  (1/FPS) * (num_vehicles-1) / 3600.0 # hour
    grouped["x0"] = grouped["Polar_X_Int"] * grouped["Polar_Y"]
    grouped["xt"] = grouped["Next_Polar_X_Int"] * grouped["Next_Polar_Y"]
    grouped["xL0"] = grouped["x0"] + grouped["Space_Hdwy"]
    grouped["xLt"] = grouped["xt"] + grouped["Next_Space_Hdwy"]
    grouped["TTD"] = (grouped["xt"]-grouped["x0"]) / 1000.0 # km
    grouped["Area"] = 0.5*(1/FPS/3600.0)*(grouped["xL0"]-grouped["x0"] + grouped["xLt"]-grouped["xt"] + 2*avg_bike_length)/1000.0
    grouped["Area"] = grouped["Area"].astype(np.float64).clip(lower=0)
    grouped = grouped[grouped['Area'] > 0]
    grouped["Density"] = grouped["TTT"] / grouped["Area"]
    grouped["Flow"] = grouped["TTD"] / grouped["Area"]
    grouped["Speed"] = grouped["Flow"] / grouped["Density"]
    grouped["Vehicle_IDs"] = grouped[["Preceding", "Vehicle_ID"]].values.tolist()
    
    grouped = grouped[["Global_Time", "Vehicle_IDs", "Density", "Flow", "Speed", "TTT", "TTD"]]
    
    grouped = grouped.dropna()
    return grouped

