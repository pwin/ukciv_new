This note refers to https://christiandwood.com/experiments/ukciv/ and the data that supports it.  The challenge is to take all the data and create a sound and well-structured knowledge graph that is based on the 'gist' ontology 14.1.0 from Semantic Arts, the PROV-O and DCAT ontologies from W3C and using RDF 1.2 where that is sensible.

Throughout use the SemopsSystem and related.

Use uv to set up the folder.  In due course this will have a remote repo.

Build this in a way that the releases can be in named graphs and versioned.  a consolidation of a specific set of versions can then be created in a named graph using owl:imports .  Create a mechanism for updating

The sources are listed in the map itself: open the Almanac (the book icon, top right) and go to Sources. Each one shows its publisher, licence and release, and the exact files used. The same list is machine-readable at christiandwood.com/experiments/ukciv/data/sources.json, with a checksum for every file. The code is in ukciv-source.zip (linked from the ? panel); its README explains how the figures are made, and docs/DATA_CONTRACTS.md describes every data file. On history: each build uses the latest release of each source, so the map is a snapshot rather than a time series. Updating means pointing each source at its new release and rebuilding. Thanks for the link, I'll take a look.


Sources
Annual Survey of Hours and Earnings, resident analysis, 2026 (provisional)
Median gross annual pay of full-time employees, by where they live, 2026 (provisional): every local authority, region and nation. A 1% sample of jobs, so small areas are imprecise; employees only, not the self-employed.
Office for National Statistics (via Nomis) · Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open Government Licence v3.0 · ASHE 2026 (provisional), resident analysis · homepage

https://www.nomisweb.co.uk/api/v01/dataset/NM_30_1.data.csv?geography=2092957697TYPE424,2092957697TYPE480,2092957697TYPE499&date=2026&sex=8&item=2&pay=7&measures=20100&select=geography_code,geography_name,obs_value,obs_status	2026-12-07
0.0 MB
Connected Nations 2026: fixed broadband coverage by local authority (July 2026)
Share of premises (homes and businesses) where gigabit-capable broadband is available, by local authority, July 2026: Ofcom's count of premises with gigabit availability ÷ all premises. Availability, not take-up.
Ofcom · Open Government Licence (Ofcom provides the Connected Nations data on an open basis under the OGL) · Connected Nations 2026, July 2026 · homepage

https://www.ofcom.org.uk/siteassets/resources/documents/research-and-data/multi-sector/infrastructure-research/connected-nations-2026/202607-fixed-broadband-coverage.zip	2026-12-08
31.7 MB
UK airport data 2025: terminal passengers (Table 09) and freight (Table 13.2)
Terminal passengers at each UK reporting airport in 2025 and 2024 (arriving plus departing, transit passengers excluded: each journey through an airport counts once on the way in and once on the way out) and freight set down and picked up, in tonnes. Channel Islands and Isle of Man airports are left out.
Civil Aviation Authority · CAA statistics: free to use with the CAA cited as the source; the CAA forbids selling its statistical data on to a third party and gives no warranty (not OGL) · CAA airport data 2025 · homepage

https://www.caa.co.uk/Documents/Download/24007/87fb7670-4e10-4aeb-942d-509238aa25a1/17551	2026-12-08
0.0 MB
https://www.caa.co.uk/Documents/Download/24007/87fb7670-4e10-4aeb-942d-509238aa25a1/17515	2026-12-08
0.0 MB
Industry of residents in employment: Census 2021 (England, Wales, Northern Ireland) and Scotland's Census 2022
Usual residents aged 16 and over in employment in the week before the census, by the industry they work in (SIC 2007 sections), counted where they live. England, Wales and Northern Ireland are from Census 2021 (March 2021, during the pandemic, when many people were furloughed), Scotland from its Census 2022 (March 2022). Aggregated to local authorities, regions and the UK.
Office for National Statistics (Nomis); National Records of Scotland; NISRA; Public Health Scotland (data zone lookup) · Open Government Licence v3.0. Contains ONS, National Records of Scotland and NISRA census data © Crown copyright; data zone lookup © Public Health Scotland · Census 2021 (England, Wales, Northern Ireland) and Scotland's Census 2022 · homepage

https://www.nomisweb.co.uk/output/census/2021/census2021-ts060.zip	2026-12-07
1.0 MB
https://www.opendata.nhs.scot/dataset/9f942fdb-e59e-44f5-b534-d6e17229cc7b/resource/4ba68159-7373-4f73-9429-bf4018b00357/download/dz2022_codes_and_labels_20261005.csv	2026-12-07
1.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LAD22_LAD23_UK_LU_v1/FeatureServer/0/query?where=1%3D1&outFields=LAD22CD%2CLAD22NM%2CLAD23CD%2CLAD23NM&f=json&returnGeometry=false&orderByFields=LAD22CD&resultRecordCount=1000	2026-12-07
0.0 MB
https://build.nisra.gov.uk/en/custom/table.csv?d=PEOPLE&v=LGD14&v=INDUSTRY_CURRENT_2_DIGIT	2026-12-07
0.1 MB
https://www.scotlandscensus.gov.uk/media/zz8620251217_10_04_asdfsfgbsdtbbjutiui465in/Datazone2022.zip	2026-12-07
88.4 MB
ETOPO 2022 global relief model (15 arc-second)
Land elevation and sea depth, sampled every arc-minute (about 1 by 2 km, some 80 samples per hex). Each hex's relief (flat, hills, mountains, peaks) comes from the mean and spread (standard deviation) of the land samples inside it.
NOAA National Centers for Environmental Information (via ERDDAP) · Public domain (U.S. Government work); cite NOAA NCEI ETOPO 2022, doi:10.25921/fd45-gt74 · ETOPO 2022, 15 arc-second, sampled every arc-minute · homepage

https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(48.4):4:(62.6)%5D%5B(-13.0):4:(6.0)%5D	2026-12-07
39.9 MB
Indices of multiple deprivation: England 2025, Wales 2025, Scotland 2020v2, Northern Ireland 2017
Each nation's index of multiple deprivation ranks its own small areas (England's and Wales's LSOAs, Scotland's data zones, Northern Ireland's Super Output Areas). For each local authority: the share of its small areas in its nation's most deprived 10%. The four indices measure different things over different years, so compare places within a nation, not across nations.
MHCLG; Welsh Government; Scottish Government; NISRA (via OpenDataNI) · Open Government Licence v3.0. Contains public sector information licensed under the Open Government Licence v3.0 (MHCLG, Welsh Government, Scottish Government, NISRA) · IoD 2025 in England, WIMD 2025 in Wales, SIMD 2020v2 in Scotland, NIMDM 2017 in Northern Ireland · homepage

https://assets.publishing.service.gov.uk/media/691dece32c6b98ecdbc500d5/File_1_IoD2025_Index_of_Multiple_Deprivation.xlsx	2026-12-08
1.5 MB
https://admin.opendatani.gov.uk/dataset/e202fde9-7f0b-4d88-8711-e18a8817cff8/resource/60f31f62-53e7-424c-8fb5-d3b1c66ea277/download/nimdm2017-soa.csv	2026-12-08
0.4 MB
https://www.gov.scot/binaries/content/documents/govscot/publications/statistics/2020/01/scottish-index-of-multiple-deprivation-2020-data-zone-look-up-file/documents/scottish-index-of-multiple-deprivation-data-zone-look-up/scottish-index-of-multiple-deprivation-data-zone-look-up/govscot%3Adocument/SIMD%2B2020v2%2B-%2Bdatazone%2Blookup%2B-%2Bupdated%2B2025.xlsx	2026-12-08
1.3 MB
https://www.gov.wales/sites/default/files/statistics-and-research/2026-09/notes-on-lower-layer-super-output-area-lsoa-lookup-spreadsheet-for-the-welsh-index-of-multiple-deprivation-wimd-2025.ods	2026-12-08
0.2 MB
Port freight statistics 2025: PORT0101 (major ports' tonnage by direction) and the port list
Freight tonnage through each major UK port in 2025 and 2024, inwards and outwards (domestic and international traffic together), placed at the DfT's rough mapping location or, where it gives none, by hand at the main harbour.
Department for Transport · Open Government Licence v3.0 · DfT port freight 2025 · homepage

https://assets.publishing.service.gov.uk/media/6888c795048fff613a4d5ae9/Major_and_Minor_Port_List_for_Freight_Statistics.ods	2026-12-08
0.0 MB
https://assets.publishing.service.gov.uk/media/6a62202b2dc18ebe4c3b2b06/port0101.ods	2026-12-08
1.1 MB
Power stations in the United Kingdom, May 2026 (DUKES 5.11)
The major power producers' stations with their technology, fuel, installed capacity, year commissioned and location. The map uses the nuclear stations, the large gas-fired stations and the large hydro schemes.
Department for Energy Security and Net Zero (DESNZ), Digest of UK Energy Statistics · Open Government Licence v3.0. Contains public sector information licensed under the Open Government Licence v3.0 · DUKES 5.11, May 2026 · homepage

https://assets.publishing.service.gov.uk/media/6a6a365b0ddb7e4831c629f3/DUKES_5.11.xlsx	2026-12-07
1.2 MB
Elexon BMRS: balancing mechanism units and live generation
Great Britain's electricity generation as it happens: the national mix by fuel every five minutes (FUELINST), and each balancing mechanism unit's physical notification, the output it has told the grid it will generate this half hour. The map matches units to its power stations by hand and reads the live figures through its own server, refreshed every five minutes. Northern Ireland is not covered, and stations embedded in local networks, most solar farms among them, have no live figure.
Elexon · BMRS open data licence. Contains BMRS data © Elexon Limited copyright and database right 2026 · Elexon BM units, 2026-12-14 · homepage · licence

https://data.elexon.co.uk/bmrs/api/v1/reference/bmunits/all	2026-12-14
2.2 MB
HE research grants and contracts income, 2024/25 (HESA Finance Table 5), placed with Wikidata
Each UK higher education provider's income from research grants and contracts in 2024/25, by source: UK research councils, charities, government and the NHS, industry, the EU and others. HESA Finance Table 5 is only served to browsers, so the file was downloaded by hand and is pinned by its checksum. The figures leave out the research block grants the funding bodies pay. Each university's position is its main site as Wikidata gives it, matched by UK Provider Reference Number.
HESA (Jisc) and the Office for Students · CC BY 4.0. Source: HESA / OfS. Positions from Wikidata, CC0 · HESA Finance Table 5, 2024/25 · homepage

https://www.hesa.ac.uk/data-and-analysis/finances/table-5.zip	2026-12-09
25.8 MB
MODIS land cover type (MCD12Q1, IGBP classes), 2024
Annual land cover from the MODIS satellites at 500 m, 2024, in the 17 IGBP classes (forest types, shrubland, savanna, grassland, wetland, cropland, built-up, snow, barren, water). Sampled on a 0.8 km lattice inside each hex to give its dominant cover and land-cover shares. A global classification: it calls much of lowland Britain's hedged pasture "savanna" (grass with scattered trees) and lumps rough grazing and moorland into "grassland".
NASA LP DAAC (MCD12Q1 v6.1), served by NASA Global Imagery Browse Services (GIBS) · NASA open data: no restrictions on use; cite Friedl, M. & Sulla-Menashe, D., MCD12Q1 v061, NASA EOSDIS LP DAAC, doi:10.5067/MODIS/MCD12Q1.061 · MODIS MCD12Q1 v6.1, 2024 (IGBP), via NASA GIBS · homepage

https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_IGBP_Land_Cover_Type.xml	2026-12-07
0.0 MB
https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=MODIS_Combined_L3_IGBP_Land_Cover_Type_Annual&STYLES=&CRS=EPSG:4326&BBOX=49.7,-9.0,61.0,2.2&WIDTH=2800&HEIGHT=2825&FORMAT=image/png&TIME=2024-01-01	2026-12-07
0.6 MB
UK Sea Fisheries Statistics 2025, Section 2: landings into UK ports by UK vessels (Table 2.13)
The quantity and value of fish and shellfish landed by UK vessels at each UK port, 2021 to 2025, split into demersal fish, pelagic fish and shellfish. Landings by foreign vessels are not included. Official statistics, no longer accredited: the designation was suspended in December 2024 and cancelled in October 2026 while the MMO improves its methods.
Marine Management Organisation · Open Government Licence v3.0 · MMO UK Sea Fisheries Statistics 2025 · homepage

https://assets.publishing.service.gov.uk/media/6ae1c6a09bca21f1c5036e4f/Section_2_Landings_2025.ods	2026-12-08
0.3 MB
National Parks (December 2022) Boundaries GB BGC (V4)
Boundaries of the 15 national parks in Great Britain (10 in England, including the Broads, 3 in Wales and 2 in Scotland), generalised to 20 m. Northern Ireland has no national parks.
Office for National Statistics · Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open Government Licence v.3.0. Contains OS data © Crown copyright and database right 2026 · ONS National Parks, December 2022 boundaries (V4) · homepage

https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/National_Parks_December_2022_Boundaries_GB_BGC_V4/FeatureServer/0/query?where=1%3D1&outFields=NPARK22CD%2CNPARK22NM%2CLONG%2CLAT&f=geojson&outSR=4326&orderByFields=NPARK22CD	2026-12-08
1.3 MB
Natural Earth 1:10m (countries, lakes, rivers, with the Europe supplements)
Neighbouring land (Ireland, France, Norway, the Isle of Man and the Channel Islands; shown fogged, because the Crown Dependencies are outside UK statistics), large lakes and lochs, and major rivers. 1:10m line work plus Natural Earth's more detailed Europe supplements, pinned to release v5.1.2.
Natural Earth · Public domain · Natural Earth v5.1.2 (1:10m and Europe supplements) · homepage

https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_admin_0_countries.geojson	2026-12-07
13.3 MB
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_lakes.geojson	2026-12-07
5.0 MB
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_lakes_europe.geojson	2026-12-07
1.0 MB
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_rivers_europe.geojson	2026-12-07
2.5 MB
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_rivers_lake_centerlines.geojson	2026-12-07
7.3 MB
Natural Earth 1:10m roads and railways
Motorways, major A roads and main railways in the UK, as 1:10m line work. Shown as map art (roads and rail between hex centres), not as statistics: the alignment dates from Natural Earth's older releases, carries no traffic data, and the rail layer holds only the main lines. Files are pinned to the natural-earth-vector release v5.1.2.
Natural Earth · Public domain · Natural Earth v5.1.2 (1:10m) · homepage

https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_railroads.geojson	2026-12-08
39.6 MB
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_roads.geojson	2026-12-08
50.5 MB
Offshore oil and gas fields and their 2025 production (PPRS)
Each offshore oil and gas field's centre, type, status and operator, and its 2025 production of oil, condensate and gas by mass, summed from the operators' monthly Petroleum Production Reporting System returns. Contains information provided by the North Sea Transition Authority and/or other third parties.
North Sea Transition Authority · NSTA User Agreement: free to use non-commercially, with the attribution statement "Contains information provided by the North Sea Transition Authority and/or other third parties." (not OGL) · NSTA field production (PPRS) 2025 · homepage

https://services-eu1.arcgis.com/OZMfUznmLTnWccBc/arcgis/rest/services/Offshore_hydrocarbon_fields_(WGS84)/FeatureServer/0/query?where=1%3D1&outFields=FIELDNAME%2CNAME_SHORT%2CFIELDTYPE%2CSTATUS%2CCURR_OPER%2CPROD_DATE&returnGeometry=false&returnCentroid=true&outSR=4326&orderByFields=FIELDNAME&f=json	2026-12-08
0.1 MB
https://services-eu1.arcgis.com/OZMfUznmLTnWccBc/arcgis/rest/services/UKCS_hydrocarbon_field_production_reports_PPRS_points_(WGS84)/FeatureServer/0/query?where=PERIODYR%3D%272025%27&groupByFieldsForStatistics=FIELDNAME%2CLOCATION&outStatistics=%5B%7B%22statisticType%22%3A%22sum%22%2C%22onStatisticField%22%3A%22OILPRODMAS%22%2C%22outStatisticFieldName%22%3A%22oil_t%22%7D%2C%7B%22statisticType%22%3A%22sum%22%2C%22onStatisticField%22%3A%22GCONDMASS%22%2C%22outStatisticFieldName%22%3A%22cond_t%22%7D%2C%7B%22statisticType%22%3A%22sum%22%2C%22onStatisticField%22%3A%22AGASPRODMA%22%2C%22outStatisticFieldName%22%3A%22agas_t%22%7D%2C%7B%22statisticType%22%3A%22sum%22%2C%22onStatisticField%22%3A%22DGASPRODMA%22%2C%22outStatisticFieldName%22%3A%22dgas_t%22%7D%2C%7B%22statisticType%22%3A%22count%22%2C%22onStatisticField%22%3A%22OBJECTID%22%2C%22outStatisticFieldName%22%3A%22returns%22%7D%5D&orderByFields=FIELDNAME&f=json	2026-12-08
0.0 MB
Local Authority Districts (December 2024) boundaries, and LAD to ITL lookup
The 361 local authority districts of the UK (generalised, clipped to the coastline) and the official lookup from each district to its International Territorial Level (ITL, January 2025) regions. The map's 12 regions are the ITL1 regions: the nine English regions, Wales, Scotland and Northern Ireland.
Office for National Statistics (Open Geography Portal) · Open Government Licence v3.0. Contains OS data © Crown copyright and database right 2024; contains National Statistics data © Crown copyright and database right 2024 · LAD December 2024 (BGC); ITL January 2025 · homepage

https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/ITL125_ITL225_ITL325_LAU125_LAD24_UK_LU/FeatureServer/0/query?where=1%3D1&outFields=LAD24CD%2CLAD24NM%2CITL125CD%2CITL125NM&f=json&returnGeometry=false&orderByFields=LAD24CD&resultRecordCount=1000	2026-12-07
0.0 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Local_Authority_Districts_December_2024_Boundaries_UK_BGC/FeatureServer/0/query?where=1%3D1&outFields=LAD24CD%2CLAD24NM%2CLONG%2CLAT&f=geojson&outSR=4326	2026-12-07
19.6 MB
Regional gross domestic product: ITL regions and local authorities, 1998 to 2024
Gross domestic product at current market prices (balanced regional accounts), 2024, for the UK, the ITL1 regions and the 361 local authorities. GDP is counted where the work is done (workplace based). The UK total includes Extra-Regio (mostly offshore oil and gas), which belongs to no region.
Office for National Statistics · Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open Government Licence v3.0 · ONS regional GDP (balanced), 2024, current prices · homepage

https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tlcnortheast/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestlcnortheast.xlsx	2026-12-08
0.5 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tldnorthwest/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestldnorthwest.xlsx	2026-12-08
1.3 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tleyorkshireandthehumber/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestleyorkshireandthehumber.xlsx	2026-12-08
0.6 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tlfeastmidlands/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestlfeastmidlands.xlsx	2026-12-08
1.3 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tlgwestmidlands/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestlgwestmidlands.xlsx	2026-12-08
1.1 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tlheastofengland/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestlheast.xlsx	2026-12-08
1.6 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tlilondon/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestlilondon.xlsx	2026-12-08
1.2 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tljsoutheast/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestljsoutheast.xlsx	2026-12-08
2.3 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tlksouthwest/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestlksouthwest.xlsx	2026-12-08
1.0 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tllwales/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestllwales.xlsx	2026-12-08
0.8 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tlmscotland/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestlmscotland.xlsx	2026-12-08
1.2 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region/tlnnorthernireland/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiestlnnorthernireland.xlsx	2026-12-08
0.4 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossdomesticproductallnutslevelregions/1998to2024/regionalgrossdomesticproductgdpbyallinternationalterritoriallevelitlregions.xlsx	2026-12-07
0.7 MB
https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/regionalgrossdomesticproductlocalauthorities/1998to2024/regionalgrossdomesticproductgdplocalauthorities.xlsx	2026-12-07
1.0 MB
Population estimates for the UK, England, Wales, Scotland and Northern Ireland: mid-2025
Usual resident population at 30 June, mid-2020 to mid-2025, for the UK, its countries, the English regions and every local authority, on current boundaries; plus population by single year of age and land area. The latest year is each area's population on the map; 2021 to the latest year gives its growth.
Office for National Statistics (with National Records of Scotland and NISRA) · Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open Government Licence v3.0 · ONS mid-year population estimates, mid-2025 · homepage

https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/populationestimatesforukenglandandwalesscotlandandnorthernireland/mid2025/mye25tablesuk.xlsx	2026-12-07
1.0 MB
OurAirports airport data
Each UK airport's position and IATA code, joined to the CAA tables by ICAO code. Pinned to commit 69874f6 of the ourairports-data repository (the live file is regenerated daily).
OurAirports · Public domain · OurAirports, commit 69874f6 · homepage

https://raw.githubusercontent.com/davidmegginson/ourairports-data/69874f68af39c46adab0c81217c8d0ce9cd39285/airports.csv	2026-12-08
12.8 MB
Price Index of Private Rents, UK: monthly price statistics (18 November 2026)
Average monthly private rent (all current tenancies, not just new lets) for local authorities in England and Wales, Scotland's rental market areas, England's regions and the four nations. Scottish councils' rents are their rental market areas' rents weighted by residents. Northern Ireland is published by rental market area only, so the map has its national figure.
Office for National Statistics · Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open Government Licence v3.0. Broad Rental Market Areas and data zone centroids: Open Government Licence; © Scottish Government, contains Ordnance Survey data © Crown copyright and database right 2015 and 2020. Data zone populations and lookup: Open Government Licence; © Public Health Scotland · ONS Price Index of Private Rents, 2026-10 · homepage

https://maps.data.gov.scot/arcgis/rest/services/DataZones2011/MapServer/0/query?where=1%3D1&outFields=dzcode&outSR=4326&f=geojson	2026-12-07
1.0 MB
https://www.opendata.nhs.scot/dataset/9f942fdb-e59e-44f5-b534-d6e17229cc7b/resource/395476ab-0720-4740-be07-ff4467141352/download/dz2011_codes_and_labels_21042020.csv	2026-12-07
1.0 MB
https://www.opendata.nhs.scot/api/3/action/datastore_search?resource_id=c505f490-c201-44bd-abd1-1bd7a64285ee&filters=%7B%22Year%22%3A2021%2C%22Sex%22%3A%22All%22%7D&fields=DataZone%2CAllAges&limit=10000	2026-12-07
0.3 MB
https://www.ons.gov.uk/file?uri=/economy/inflationandpriceindices/datasets/priceindexofprivaterentsukmonthlypricestatistics/18november2026/priceindexofprivaterentsukmonthlypricestatistics10.xlsx	2026-12-07
18.9 MB
https://maps.data.gov.scot/arcgis/rest/services/BroadRentalMarketAreas/MapServer/0/query?where=1%3D1&outFields=brmacode%2Cbrmaname&outSR=4326&f=geojson	2026-12-07
9.7 MB
Renewable Energy Planning Database, October 2026 (Q3 2026)
Every UK renewable electricity and storage project of 150 kW or more through the planning system, with its technology, capacity, status and location. The map uses the operational sites: onshore and offshore wind, solar, battery storage, biomass and pumped storage. Small rooftop and farm schemes below 150 kW are not in the database.
Department for Energy Security and Net Zero (DESNZ) · Open Government Licence v3.0. Contains public sector information licensed under the Open Government Licence v3.0 · REPD October 2026 (Q3 2026) · homepage

https://assets.publishing.service.gov.uk/media/6af42ff0a4004bdbe54e54a5/REPD_Publication_Q3_2026.csv	2026-12-07
5.2 MB
Travel to Work Areas (2011), small-area lookups, populations and workplace jobs (BRES), and built-up areas (2022)
The 228 Travel to Work Areas of 2011 (the UK's nearest equivalent of US metro areas), the small-area populations and lookups that share each district's figures out to the TTWAs it overlaps (Census 2021 output areas in England and Wales, mid-2021 data zone estimates in Scotland, mid-2020 Small Area estimates in Northern Ireland), the workplace jobs that share district GDP out instead (Business Register and Employment Survey 2024, by 2021 LSOA and 2011 data zone; Great Britain only), and the 2022 built-up areas of Great Britain, which place each city.
Office for National Statistics (Open Geography Portal, Nomis, BRES); National Records of Scotland and Public Health Scotland; NISRA · Open Government Licence v3.0. Contains OS data © Crown copyright and database right; contains ONS, NRS and NISRA data © Crown copyright; Scottish population and lookup data © Public Health Scotland · TTWA 2011; small-area populations: Census 2021 (E&W), mid-2021 (Scotland), mid-2020 (NI); workplace jobs: BRES 2024 (GB); BUA 2022 (GB) · homepage

https://www.nisra.gov.uk/system/files/statistics/SAPE20-SA-Totals.xlsx	2026-12-07
3.2 MB
https://www.nomisweb.co.uk/api/v01/dataset/NM_189_1.data.csv?geography=2092957701TYPE231&date=2024&industry=37748736&employment_status=4&measure=1&measures=20100&select=geography_code,obs_value&recordoffset=0	2026-12-07
0.1 MB
https://www.nomisweb.co.uk/api/v01/dataset/NM_189_1.data.csv?geography=2092957703TYPE151&date=2024&industry=37748736&employment_status=4&measure=1&measures=20100&select=geography_code,obs_value&recordoffset=0	2026-12-07
0.4 MB
https://www.nomisweb.co.uk/api/v01/dataset/NM_189_1.data.csv?geography=2092957703TYPE151&date=2024&industry=37748736&employment_status=4&measure=1&measures=20100&select=geography_code,obs_value&recordoffset=25000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/BUA_2022_GB/FeatureServer/0/query?where=1%3D1&outFields=BUA22CD%2CBUA22NM%2CLONG%2CLAT%2CShape__Area&f=json&returnGeometry=false&orderByFields=BUA22CD&resultRecordCount=1000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/BUA_2022_GB/FeatureServer/0/query?where=1%3D1&outFields=BUA22CD%2CBUA22NM%2CLONG%2CLAT%2CShape__Area&f=json&returnGeometry=false&orderByFields=BUA22CD&resultOffset=1000&resultRecordCount=1000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/BUA_2022_GB/FeatureServer/0/query?where=1%3D1&outFields=BUA22CD%2CBUA22NM%2CLONG%2CLAT%2CShape__Area&f=json&returnGeometry=false&orderByFields=BUA22CD&resultOffset=2000&resultRecordCount=1000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/BUA_2022_GB/FeatureServer/0/query?where=1%3D1&outFields=BUA22CD%2CBUA22NM%2CLONG%2CLAT%2CShape__Area&f=json&returnGeometry=false&orderByFields=BUA22CD&resultOffset=3000&resultRecordCount=1000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/BUA_2022_GB/FeatureServer/0/query?where=1%3D1&outFields=BUA22CD%2CBUA22NM%2CLONG%2CLAT%2CShape__Area&f=json&returnGeometry=false&orderByFields=BUA22CD&resultOffset=4000&resultRecordCount=1000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/BUA_2022_GB/FeatureServer/0/query?where=1%3D1&outFields=BUA22CD%2CBUA22NM%2CLONG%2CLAT%2CShape__Area&f=json&returnGeometry=false&orderByFields=BUA22CD&resultOffset=5000&resultRecordCount=1000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/BUA_2022_GB/FeatureServer/0/query?where=1%3D1&outFields=BUA22CD%2CBUA22NM%2CLONG%2CLAT%2CShape__Area&f=json&returnGeometry=false&orderByFields=BUA22CD&resultOffset=6000&resultRecordCount=1000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/BUA_2022_GB/FeatureServer/0/query?where=1%3D1&outFields=BUA22CD%2CBUA22NM%2CLONG%2CLAT%2CShape__Area&f=json&returnGeometry=false&orderByFields=BUA22CD&resultOffset=7000&resultRecordCount=1000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/BUA_2022_GB/FeatureServer/0/query?where=1%3D1&outFields=BUA22CD%2CBUA22NM%2CLONG%2CLAT%2CShape__Area&f=json&returnGeometry=false&orderByFields=BUA22CD&resultOffset=8000&resultRecordCount=1000	2026-12-07
0.1 MB
https://www.nomisweb.co.uk/output/census/2021/census2021-ts001.zip	2026-12-07
1.9 MB
https://www.opendata.nhs.scot/dataset/9f942fdb-e59e-44f5-b534-d6e17229cc7b/resource/395476ab-0720-4740-be07-ff4467141352/download/dz2011_codes_and_labels_21042020.csv	2026-12-07
1.0 MB
https://www.opendata.nhs.scot/api/3/action/datastore_search?resource_id=c505f490-c201-44bd-abd1-1bd7a64285ee&filters=%7B%22Year%22%3A2021%2C%22Sex%22%3A%22All%22%7D&fields=DataZone%2CAllAges&limit=10000	2026-12-07
0.3 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LAD22_LAD23_UK_LU_v1/FeatureServer/0/query?where=1%3D1&outFields=LAD22CD%2CLAD23CD&f=json&returnGeometry=false&orderByFields=LAD22CD&resultRecordCount=1000	2026-12-07
0.0 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=2000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=4000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=6000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=8000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=10000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=12000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=14000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=16000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=18000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=20000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=22000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=24000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=26000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=28000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=30000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=32000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=34000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=36000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=38000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=40000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa/FeatureServer/0/query?where=1%3D1&outFields=LSOA11CD%2CTTWA11CD&f=json&returnGeometry=false&orderByFields=LSOA11CD&resultOffset=42000&resultRecordCount=2000	2026-12-07
0.0 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/SA11_LSOA11_LAD18_NI_LU_classificationv2_942e0f54c76a4998becb14986dc0b0ca/FeatureServer/0/query?where=1%3D1&outFields=SA11CD%2CLSOA11CD%2CLAD18CD&f=json&returnGeometry=false&orderByFields=SA11CD&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/SA11_LSOA11_LAD18_NI_LU_classificationv2_942e0f54c76a4998becb14986dc0b0ca/FeatureServer/0/query?where=1%3D1&outFields=SA11CD%2CLSOA11CD%2CLAD18CD&f=json&returnGeometry=false&orderByFields=SA11CD&resultOffset=2000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/SA11_LSOA11_LAD18_NI_LU_classificationv2_942e0f54c76a4998becb14986dc0b0ca/FeatureServer/0/query?where=1%3D1&outFields=SA11CD%2CLSOA11CD%2CLAD18CD&f=json&returnGeometry=false&orderByFields=SA11CD&resultOffset=4000&resultRecordCount=2000	2026-12-07
0.0 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=1000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=2000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=3000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=4000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=5000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=6000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=7000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=8000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=9000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=10000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=11000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=12000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=13000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=14000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=15000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=16000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=17000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=18000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=19000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=20000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=21000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=22000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=23000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=24000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=25000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=26000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=27000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=28000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=29000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=30000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=31000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=32000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=33000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=34000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=35000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=36000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=37000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=38000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=39000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=40000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=41000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=42000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=43000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=44000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=45000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=46000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=47000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=48000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=49000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=50000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=51000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=52000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=53000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=54000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=55000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=56000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=57000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=58000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=59000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=60000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=61000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=62000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=63000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=64000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=65000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=66000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=67000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=68000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=69000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=70000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=71000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=72000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=73000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=74000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=75000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=76000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=77000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=78000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=79000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=80000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=81000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=82000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=83000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=84000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=85000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=86000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=87000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=88000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=89000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=90000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=91000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=92000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=93000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=94000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=95000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=96000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=97000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=98000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=99000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=100000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=101000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=102000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=103000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=104000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=105000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=106000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=107000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=108000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=109000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=110000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=111000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=112000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=113000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=114000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=115000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=116000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=117000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=118000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=119000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=120000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=121000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=122000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=123000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=124000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=125000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=126000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=127000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=128000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=129000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=130000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=131000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=132000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=133000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=134000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=135000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=136000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=137000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=138000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=139000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=140000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=141000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=142000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=143000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=144000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=145000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=146000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=147000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=148000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=149000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=150000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=151000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=152000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=153000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=154000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=155000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=156000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=157000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=158000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=159000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=160000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=161000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=162000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=163000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=164000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=165000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=166000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=167000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=168000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=169000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=170000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=171000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=172000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=173000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=174000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=175000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=176000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=177000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=178000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=179000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=180000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=181000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=182000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=183000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=184000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=185000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=186000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=187000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/OA_LSOA_MSOA_EW_DEC_2021_LU_v3/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CLSOA21CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=188000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=2000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=4000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=6000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=8000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=10000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=12000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=14000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=16000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=18000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=20000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=22000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=24000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=26000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=28000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=30000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=32000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=34000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=36000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=38000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=40000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=42000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=44000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=46000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=48000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=50000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=52000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=54000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=56000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=58000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=60000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=62000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=64000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=66000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=68000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=70000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=72000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=74000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=76000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=78000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=80000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=82000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=84000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=86000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=88000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=90000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=92000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=94000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=96000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=98000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=100000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=102000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=104000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=106000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=108000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=110000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=112000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=114000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=116000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=118000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=120000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=122000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=124000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=126000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=128000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=130000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=132000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=134000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=136000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=138000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=140000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=142000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=144000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=146000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=148000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=150000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=152000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=154000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=156000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=158000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=160000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=162000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=164000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=166000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=168000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=170000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=172000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=174000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=176000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=178000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=180000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=182000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=184000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=186000&resultRecordCount=2000	2026-12-07
0.2 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022/FeatureServer/0/query?where=1%3D1&outFields=OA21CD%2CTTWA11CD%2CLAD22CD&f=json&returnGeometry=false&orderByFields=OA21CD&resultOffset=188000&resultRecordCount=2000	2026-12-07
0.1 MB
https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/TTWA_2011_UK_BSC/FeatureServer/0/query?where=1%3D1&outFields=TTWA11CD%2CTTWA11NM%2CLABX%2CLABY&f=geojson&outSR=4326	2026-12-07
2.9 MB
UK House Price Index: average prices (release 2026-09)
The UK House Price Index's average price for every local authority, region and nation: a mix-adjusted average of completed sales (a geometric mean, not a median), the latest month published.
HM Land Registry, Registers of Scotland, Land & Property Services Northern Ireland and the Office for National Statistics · Open Government Licence v3.0. Contains HM Land Registry data © Crown copyright and database right 2026; contains Registers of Scotland and LPS data © Crown copyright · UK HPI, 2026-09 (release 2026-09) · homepage

https://publicdata.landregistry.gov.uk/market-trend-data/house-price-index-data/Average-prices-2026-09.csv	2026-12-07
7.6 MB
Unemployment: model-based estimates (GB) and the Annual Population Survey, July 2025 to June 2026
Unemployment rate of residents aged 16+, July 2025 to June 2026. Great Britain's local authorities use ONS's model-based estimates (the survey combined with claimant counts, so every authority has one); Northern Ireland's councils, the regions and the nations use the Annual Population Survey directly.
Office for National Statistics (via Nomis) · Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open Government Licence v3.0 · ONS model-based unemployment (GB) and APS, July 2025 to June 2026 · homepage

https://www.nomisweb.co.uk/api/v01/dataset/NM_17_5.data.csv?geography=2092957697TYPE424,2092957697TYPE480,2092957697TYPE499&date=2026-06&variable=83&measures=20599,21001,21002&select=geography_code,geography_name,measures_name,obs_value,obs_status	2026-12-07
0.1 MB
https://www.nomisweb.co.uk/api/v01/dataset/NM_127_1.data.csv?geography=2092957698TYPE424&date=2026-06&measures=20100&select=geography_code,geography_name,item_name,obs_value	2026-12-07
0.0 MB
UK World Heritage Sites: positions from Wikidata
One point for each of the UK's 31 World Heritage Sites (UNESCO lists 35 for the UK; four are in overseas territories), from Wikidata's World Heritage Site ids and coordinates. Names, inscription years and categories are set in this project's code and checked against UNESCO's list for the UK; UNESCO's own data is not reused. For a site in several countries the point is in the UK part.
Wikidata · CC0 1.0 (public domain) · Wikidata, World Heritage Sites in the UK (list current to the 2026 session) · homepage

https://query.wikidata.org/sparql?query=SELECT+%3Fwhs+%3Fitem+%3Flabel+%3Flon+%3Flat+%3Fvia+WHERE+%7B%0A++%7B+SELECT+%3Fwhs+%28MIN%28%3Fkey%29+AS+%3Fpick%29+WHERE+%7B%0A++++++%3Fi+wdt%3AP757+%3Fraw+.%0A++++++%3Fi+wdt%3AP17+wd%3AQ145+.%0A++++++FILTER%28%21CONTAINS%28%3Fraw%2C+%22-%22%29%29%0A++++++FILTER+NOT+EXISTS+%7B+%3Fi+p%3AP1435+%3Fd+.+%3Fd+ps%3AP1435+wd%3AQ9259+%3B+pq%3AP582+%3Fend+.+%7D%0A++++++OPTIONAL+%7B+%3Fi+wdt%3AP131%2A+%3Fbot+.+hint%3APrior+hint%3Agearing+%22forward%22+.+%3Fbot+wdt%3AP31+wd%3AQ46395+.+%7D%0A++++++FILTER%28%21BOUND%28%3Fbot%29%29%0A++++++%3Fi+wikibase%3Asitelinks+%3Fn+.%0A++++++OPTIONAL+%7B+%3Fi+rdfs%3Alabel+%3Fl+.+FILTER%28LANG%28%3Fl%29+%3D+%22en%22%29+%7D%0A++++++OPTIONAL+%7B+%3Fi+wdt%3AP625+%3Fc+.%0A++++++++FILTER%28geof%3Alongitude%28%3Fc%29+%3E+-9+%26%26+geof%3Alongitude%28%3Fc%29+%3C+2+%26%26+geof%3Alatitude%28%3Fc%29+%3E+49+%26%26+geof%3Alatitude%28%3Fc%29+%3C+61%29+%7D%0A++++++OPTIONAL+%7B+%3Fi+wdt%3AP527+%3Fp+.+%3Fp+wdt%3AP17+wd%3AQ145+.+%3Fp+wdt%3AP625+%3Fpc+.%0A++++++++FILTER%28geof%3Alongitude%28%3Fpc%29+%3E+-9+%26%26+geof%3Alongitude%28%3Fpc%29+%3C+2+%26%26+geof%3Alatitude%28%3Fpc%29+%3E+49+%26%26+geof%3Alatitude%28%3Fpc%29+%3C+61%29+%7D%0A++++++BIND%28REPLACE%28%3Fraw%2C+%22%5Ba-z%5D%2B%24%22%2C+%22%22%29+AS+%3Fwhs%29%0A++++++BIND%28CONCAT%28SUBSTR%28STR%2810000+%2B+%3Fn%29%2C+2%29%2C+%22%7C%22%2C+STR%28%3Fi%29%2C+%22%7C%22%2C%0A++++++++++++++++++IF%28BOUND%28%3Fc%29%2C+%22own%22%2C+IF%28BOUND%28%3Fpc%29%2C+%22part%22%2C+%22none%22%29%29%2C+%22%7C%22%2C%0A++++++++++++++++++COALESCE%28STR%28%3Fc%29%2C+STR%28%3Fpc%29%2C+%22%22%29%2C+%22%7C%22%2C+COALESCE%28%3Fl%2C+%22%22%29%29+AS+%3Fkey%29%0A++++%7D+GROUP+BY+%3Fwhs+%7D%0A++BIND%28STRAFTER%28%3Fpick%2C+%22%7C%22%29+AS+%3Fr1%29%0A++BIND%28IRI%28STRBEFORE%28%3Fr1%2C+%22%7C%22%29%29+AS+%3Fitem%29%0A++BIND%28STRAFTER%28%3Fr1%2C+%22%7C%22%29+AS+%3Fr2%29%0A++BIND%28STRBEFORE%28%3Fr2%2C+%22%7C%22%29+AS+%3Fvia%29%0A++BIND%28STRAFTER%28%3Fr2%2C+%22%7C%22%29+AS+%3Fr3%29%0A++BIND%28STRBEFORE%28%3Fr3%2C+%22%7C%22%29+AS+%3Fwkt%29%0A++BIND%28STRAFTER%28%3Fr3%2C+%22%7C%22%29+AS+%3Flabel%29%0A++BIND%28REPLACE%28%3Fwkt%2C+%22%5EPoint%5C%5C%28%28%5B-0-9.%5D%2B%29+%28%5B-0-9.%5D%2B%29%5C%5C%29%24%22%2C+%22%241%22%29+AS+%3Flon%29%0A++BIND%28REPLACE%28%3Fwkt%2C+%22%5EPoint%5C%5C%28%28%5B-0-9.%5D%2B%29+%28%5B-0-9.%5D%2B%29%5C%5C%29%24%22%2C+%22%242%22%29+AS+%3Flat%29%0A%7D%0AORDER+BY+xsd%3Ainteger%28%3Fwhs%29%0A&format=json	2026-12-08
0.0 MB