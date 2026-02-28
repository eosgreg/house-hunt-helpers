import googlemaps
import pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd
import logging
import os
from shapely.geometry import Point
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class GoogleMaps:
    def __init__(self) -> None:
        super().__init__()
        self._api_kpi = os.getenv('GOOGLEMAPS_API_KEY')
        self.gmaps = googlemaps.Client(self._api_kpi)

    def get_api_key(self):
        return self._api_kpi

    def drive_time_distance(self, start, end):
        """
        start - string of starting place e.g. house to buy
        end - string of destination  """

        my_dist = self.gmaps.distance_matrix(
            start, end, mode="driving", units="imperial", region="GB"
        )["rows"][0]["elements"][0]

        # Printing the result
        distance = my_dist["distance"]["text"]

        duration = my_dist["duration"]["text"]

        print(
            "The drive distance to "
            + end
            + " from "
            + start
            + " is ~"
            + distance
            + " in ~"
            + duration
        )

    def publictransport_time_distance(self, start, end):
        """
        start - string of starting place e.g. house to buy
        end - string of destination   
        """

        # Requires cities name
        my_dist = self.gmaps.distance_matrix(
            start, end, mode="transit", units="imperial", region="GB"
        )["rows"][0]["elements"][0]

        # Printing the result
        distance = my_dist["distance"]["text"]

        duration = my_dist["duration"]["text"]

        print(
            "The public transport distance to "
            + end
            + " from "
            + start
            + " is ~"
            + distance
            + " in ~"
            + duration
        )


class LAData:
    def __init__(self) -> None:
        self._data_folder = Path("Data/")
        self.postcode_data = pd.read_csv(
            self._data_folder / "PCD_OA_LSOA_MSOA_LAD_FEB20_UK_LU.csv", encoding='latin-1', engine="python"
        )
        self.imd_scores_lsoa = pd.read_excel(
            self._data_folder / "File_2_-_IoD2019_Domains_of_Deprivation.xlsx",
            sheet_name="IoD2019 Domains",
        )

    def GetIMDScoresLSOA(self):
        return self.imd_scores_lsoa

    def GetPostcodeData(self):
        return self.postcode_data

    def GetPostcodeLSOA(self, postcode):
        """
        postcode of address
        Returns lsoa
        """
        return self.postcode_data[self.postcode_data["pcds"] == postcode.upper()][
            "lsoa11cd"
        ].values[0]

    def GetPostcodeLAName(self, postcode):
        return self.postcode_data[self.postcode_data["pcds"] == postcode.upper()][
            "ladnm"
        ].values[0]

    def GetIMDScoresLSOAPostcode(self, postcode):
        return self.imd_scores_lsoa[
            self.imd_scores_lsoa["LSOA code (2011)"] == self.GetPostcodeLSOA(postcode)
        ]

    def GetMultiIMDScores(self, postcodes=[]):

        dfs = []

        for postcode in postcodes:
            dfs.append(
                self.imd_scores_lsoa[
                    self.imd_scores_lsoa["LSOA code (2011)"]
                    == self.GetPostcodeLSOA(postcode)
                ]
            )

        return pd.concat(dfs)


class MapPlotting:
    def __init__(self) -> None:
        self._data_folder = Path("Data/")
        self.fp = (
            self._data_folder
            / "Lower_Layer_Super_Output_Areas_December_2011_Generalised_Clipped__Boundaries_in_England_and_Wales.shp"
        )
        self.uk_map_df = gpd.read_file(self.fp)
        self.eng_map_df = self.uk_map_df[self.uk_map_df["lsoa11cd"].str.contains("E")]
        self.eng_map_df = self.eng_map_df.to_crs("EPSG:3395")
        self._api_kpi = os.getenv('GOOGLEMAPS_API_KEY')
        self.gmaps = googlemaps.Client(self._api_kpi)

    def _JoinMapLADataDF(self, LAData):
        return self.eng_map_df.join(LAData.GetIMDScoresLSOA())

    def PostCodeToLatLon(self, postcode):
        geocode_result = self.gmaps.geocode(postcode)
        return (
            geocode_result[0]["geometry"]["location"]["lng"],
            geocode_result[0]["geometry"]["location"]["lat"],
        )

    def PlotENGMap(
        self,
        LAData,
        column="Index of Multiple Deprivation (IMD) Rank (where 1 is most deprived)",
    ):
        fig, ax = plt.subplots(1, figsize=(16, 16))
        merged_df = self._JoinMapLADataDF(LAData)

        merged_df.plot(column=column, ax=ax, cmap="coolwarm_r", legend=True)

    def PlotLAMap(
        self,
        LAData,
        postcode="se19 1sh",
        column="Index of Multiple Deprivation (IMD) Rank (where 1 is most deprived)",
        ax = None
    ):

        la_name = LAData.GetPostcodeLAName(postcode)

        if ax is None:
            fig, ax = plt.subplots(1, figsize=(16, 16))
        merged_df = self._JoinMapLADataDF(LAData)

        merged_df[merged_df["lsoa11nm"].str.contains(la_name)].plot(
            column=column, ax=ax, cmap="coolwarm_r", legend=True
        )

        merged_df[merged_df["lsoa11cd"] == LAData.GetPostcodeLSOA(postcode)].plot(
            edgecolor="black", ax=ax, facecolor="none"
        )

        home_point = Point(self.PostCodeToLatLon(postcode))
        gdf_home = gpd.GeoSeries([home_point], crs={"init": "epsg:4326"})
        gdf_home.to_crs(epsg=3395).plot(ax=ax, color="black")
