# House Hunting

A Python project for exploring potential house locations using the Google Maps API and geospatial mapping.

## What it does

This project helps with house hunting by:

- Calculating drive times and distances between postcodes
- Working out public transport journey times
- Plotting deprivation indices (IMD scores) on maps of England
- Visualising local authority areas with colour-coded statistics
- Marking specific postcodes on maps to compare neighbourhoods

## Setup

1. Install dependencies using uv:
```bash
uv sync
```

Or manually install:
```bash
uv pip install googlemaps pandas matplotlib geopandas python-dotenv
```

2. Get a Google Maps API key from the [Google Cloud Console](https://console.cloud.google.com/)

3. Create a `.env` file in the project root and add your API key:
```
GOOGLEMAPS_API_KEY=your_api_key_here
```

4. Download the required data files and place them in the `Data/` folder:
   - Postcode lookup data: `PCD_OA_LSOA_MSOA_LAD_FEB20_UK_LU.csv`
   - IMD scores: `File_2_-_IoD2019_Domains_of_Deprivation.xlsx`
   - LSOA boundaries shapefile

## Usage

Import the classes and start exploring:

```python
from HouseHuntPlotting import GoogleMaps, LAData, MapPlotting

# Check journey times
gmaps = GoogleMaps()
gmaps.drive_time_distance('SE19 1SH', 'Reading')

# Get deprivation data for a postcode
la_data = LAData()
scores = la_data.GetIMDScoresLSOAPostcode('SE19 1SH')

# Plot a local authority map
mapper = MapPlotting()
mapper.PlotLAMap(la_data, postcode='SE19 1SH')
```

## Notes

- Keep your `.env` file out of version control
- The project uses 2019 Index of Multiple Deprivation data for England
- Maps are plotted using LSOA (Lower Layer Super Output Area) boundaries
