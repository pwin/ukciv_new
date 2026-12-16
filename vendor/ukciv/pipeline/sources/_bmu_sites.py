"""Which Elexon BM units meter each DUKES or REPD row behind a map item, for the live layer.

Keyed by row ("dukes:<station name>" or "repd:<REPD Ref ID>"), so it survives changes in how rows group into map
items. Matched on 14 Dec 2026 against Elexon's unit list, using the OSUKED Power Station Dictionary (MIT licence;
github.com/OSUKED/Power-Station-Dictionary) where it still held, then unit names and codes, each checked for fuel
type and capacity and against recent physical notifications. Rows with no unit are left out: Northern Ireland,
most solar farms, small hydro and many smaller wind farms and batteries are embedded in local networks.

Registered unit capacity can be well above a farm's nameplate (Seagreen, Galloper, Thanet, South Kyle, Farr,
Aikengall IIa); their notified output fits the nameplate, so pipeline/build/live.py caps each item's capacity basis
at its mapped capacity. Marked "medium" below: matched on capacity, location or a code rather than a name.
"""

UNITS: dict[str, list[str]] = {
    "dukes:Heysham 2": ["T_HEYM27", "T_HEYM28"],  # Heysham 2
    "dukes:Torness": ["T_TORN-1", "T_TORN-2"],  # Torness
    "dukes:Sizewell B": ["T_SIZB-1", "T_SIZB-2"],  # Sizewell B
    "dukes:Hartlepool": ["T_HRTL-1", "T_HRTL-2"],  # Hartlepool
    "dukes:Heysham 1": ["T_HEYM11", "T_HEYM12"],  # Heysham 1
    "dukes:Pembroke": ["T_PEMB-11", "T_PEMB-21", "T_PEMB-31", "T_PEMB-41", "T_PEMB-51"],  # Pembroke
    "dukes:Staythorpe": ["T_STAY-1", "T_STAY-2", "T_STAY-3", "T_STAY-4"],  # Staythorpe
    "dukes:Didcot B": ["T_DIDCB5", "T_DIDCB6"],  # Didcot B
    "dukes:Grain": ["T_GRAI-6", "T_GRAI-7", "T_GRAI-8"],  # Grain
    "dukes:EP SHB LTD": ["T_SHBA-1", "T_SHBA-2"],  # EP SHB LTD
    "dukes:Connahs Quay": ["T_CNQPS-1", "T_CNQPS-2", "T_CNQPS-3", "T_CNQPS-4"],  # Connahs Quay
    "dukes:West Burton CCGT": ["T_WBURB-1", "T_WBURB-2", "T_WBURB-3"],  # West Burton CCGT
    "dukes:VPI": ["T_HUMR-1"],  # VPI
    "dukes:Seabank Power Ltd": ["T_SEAB-1", "T_SEAB-2"],  # Seabank Power Ltd
    "dukes:Saltend Power Station": ["T_SCCL-1", "T_SCCL-2", "T_SCCL-3"],  # Saltend Power Station
    "dukes:Peterhead": ["T_PEHE-1"],  # Peterhead
    "dukes:Spalding Energy Company Ltd": ["T_SPLN-1"],  # Spalding Energy Company Ltd
    "dukes:EP Langage Ltd": ["T_LAGA-1"],  # EP Langage Ltd
    "dukes:Marchwood Power": ["T_MRWD-1"],  # Marchwood Power
    "dukes:Carrington Power": ["T_CARR-1", "T_CARR-2"],  # Carrington Power
    "dukes:Severn Power Ltd": ["T_SVRP-10", "T_SVRP-20"],  # Severn Power Ltd
    "dukes:Keadby 2": ["T_KEAD-2"],  # Keadby 2
    "dukes:SUTTON BRIDGE POWER GENERATION": ["T_SUTB-1"],  # SUTTON BRIDGE POWER GENERATION
    "dukes:Rocksavage Power Company Ltd": ["T_ROCK-1"],  # Rocksavage Power Company Ltd
    "dukes:Damhead Creek": ["T_DAMC-1"],  # Damhead Creek
    "dukes:Coryton Energy Company Ltd": ["T_COSO-1"],  # Coryton Energy Company Ltd
    "dukes:Medway": ["T_MEDP-1"],  # Medway
    "dukes:Little Barford": ["T_LBAR-1"],  # Little Barford
    "dukes:Keadby": ["T_KEAD-1"],  # Keadby
    "dukes:Rye House": ["T_RYHPS-1"],  # Rye House
    "dukes:Killingholme": ["T_KILLPG-1", "T_KILLPG-2"],  # Killingholme
    "dukes:Spalding Expansion OCGT": ["T_SEEL-1"],  # Spalding Expansion OCGT
    "repd:174": ["T_DRAXX-1"],  # Drax Biomass Power Station - Unit 1
    "repd:175": ["T_DRAXX-3"],  # Drax Biomass Power Station - Unit 3
    "repd:192": ["T_DRAXX-2"],  # Drax Biomass Power Station - Unit 2
    "repd:6659": ["T_DRAXX-4"],  # Drax Biomass Power Station - Unit 4
    "repd:115": ["E_LYNE1", "E_LYNE2", "E_LYNE3"],  # Lynemouth Power Station
    "repd:155": ["E_MARK-1"],  # Markinch Biomass CHP Plant; medium: Code MARK (Markinch); BIOMASS, South Scotland GSP (Fife); 86 vs 65 MW, PN max 54. Elexon/P
    "repd:152": ["E_TGP1"],  # Tilbury Green Power
    "dukes:Sloy": ["M_SLOY-1", "T_SLOY-2", "T_SLOY-3", "M_SLOY-4"],  # Sloy
    "dukes:Glendoe Hydro Power Station": ["T_GLNDO-1"],  # Glendoe Hydro Power Station
    "dukes:Errochty": ["T_ERRO-1", "T_ERRO-2", "T_ERRO-3"],  # Errochty
    "dukes:Fasnakyle": ["T_FASN-1", "T_FASN-2", "E_FASN-3"],  # Fasnakyle
    "dukes:Clunie": ["M_CAS-CLU01"],  # Clunie; medium: PSD/bmUnitName 'Clunie Cascade'; NPSHYD 76.2 vs 61.2 MW (1.25x). Cascade unit also meters 
    "dukes:Clachan": ["E_CLAC-1"],  # Clachan
    "dukes:Rheidol Hydro Scheme Gen 2": ["E_RHEI-1"],  # Rheidol Hydro Scheme Gen 2; medium: PSD 'Rheidol' (E_RHEI-2/-3 no longer exist); Statkraft; 50 MW (PN max 50) meters the whole
    "dukes:Fasnakyle Compensation Generator - A, C": ["E_FASN-4"],  # Fasnakyle Compensation Generator - A, C
    "repd:6839": ["T_DINO-1", "T_DINO-2", "T_DINO-3", "T_DINO-4", "T_DINO-5", "T_DINO-6"],  # Dinorwig
    "repd:6841": ["T_CRUA-1", "T_CRUA-2", "T_CRUA-3", "T_CRUA-4"],  # Cruachan
    "repd:6840": ["T_FFES-1", "T_FFES-2", "T_FFES-3", "T_FFES-4"],  # Ffestiniog
    "repd:6842": ["T_FOYE-1", "T_FOYE-2"],  # Foyers
    "repd:2502": ["T_HOWBO-1", "T_HOWBO-2", "T_HOWBO-3"],  # Hornsea 2 - Optimus and Breesea
    "repd:2525": ["T_HOWAO-1", "T_HOWAO-2", "T_HOWAO-3"],  # Hornsea 1 - Heron & Njord
    "repd:2540": ["T_SGRWO-1", "T_SGRWO-2", "T_SGRWO-3", "T_SGRWO-4", "T_SGRWO-5", "T_SGRWO-6"],  # Seagreen
    "repd:2534": ["T_MOWEO-1", "T_MOWEO-2", "T_MOWEO-3"],  # Moray East
    "repd:6158": ["T_MOWWO-1", "T_MOWWO-2", "T_MOWWO-3", "T_MOWWO-4"],  # Moray West Offshore Wind Farm Project
    "repd:2532": ["T_TKNEW-1", "T_TKNWW-1"],  # Triton Knoll
    "repd:2524": ["T_EAAO-1", "T_EAAO-2"],  # East Anglia 1 (EA 1)
    "repd:2533": ["T_WLNYO-3", "T_WLNYO-4"],  # Walney 3
    "repd:2511": ["T_LARYW-1", "T_LARYW-2", "T_LARYW-3", "T_LARYW-4"],  # London Array Phase 1
    "repd:2521": ["T_BEATO-1", "T_BEATO-2", "T_BEATO-3", "T_BEATO-4"],  # Beatrice
    "repd:2543": ["T_GYMR-15", "T_GYMR-17", "T_GYMR-26", "T_GYMR-28"],  # Gwynt y Mor
    "repd:2510": ["T_GRGBW-1", "T_GRGBW-2", "T_GRGBW-3"],  # Greater Gabbard Wind Farm
    "repd:2522": ["T_NNGAO-1", "T_NNGAO-2"],  # Neart na Gaoithe
    "repd:2538": ["T_DDGNO-1", "T_DDGNO-2", "T_DDGNO-3", "T_DDGNO-4"],  # Dudgeon East
    "repd:2520": ["T_RMPNO-1", "T_RMPNO-2"],  # Rampion Offshore Wind Farm (Hastings Zone)
    "repd:2519": ["T_WDNSO-1", "T_WDNSO-2"],  # West of Duddon Sands
    "repd:2526": ["T_GANW-11", "T_GANW-13", "T_GANW-22", "T_GANW-24"],  # Galloper Wind Farm
    "repd:2512": ["T_SHRSW-1", "T_SHRSW-2"],  # Sheringham Shoal
    "repd:2499": ["T_THNTO-1", "T_THNTO-2"],  # Thanet
    "repd:2515": ["T_RCBKO-2"],  # Race Bank (Phase 1); medium: PSD 'Race Bank' (REPD 2515 and 6501). Farm split into two REPD phases; two units RACE_BANK
    "repd:6501": ["T_RCBKO-1"],  # Race Bank (Phase 2); medium: PSD 'Race Bank' (REPD 2515 and 6501). Z01 (284 MW) assigned to Phase 2 (283.5 MW) by capac
    "repd:2513": ["T_LNCSW-1", "T_LNCSW-2"],  # Centrica (Lincs)
    "repd:2539": ["T_BRBEO-1"],  # Burbo Bank Extension (Burbo Bank 2)
    "repd:2544": ["T_HMGTO-1", "T_HMGTO-2"],  # Humber Gateway A
    "repd:2545": ["T_WTMSO-1"],  # Westermost Rough A
    "repd:2500": ["T_WLNYW-1"],  # Walney 1
    "repd:2506": ["T_WLNYO-2"],  # Walney 2
    "repd:2509": ["T_OMNDW-1"],  # Ormonde Offshore
    "repd:2490": ["T_GNFSW-1"],  # Gunfleet Sands Offshore Wind Scheme
    "repd:6828": ["T_VKNGW-1", "T_VKNGW-2", "T_VKNGW-3", "T_VKNGW-4"],  # Viking Wind Farm
    "repd:4011": ["T_CLDCW-1", "T_CLDNW-1", "T_CLDSW-1"],  # Clyde Wind Farm; medium: PSD 'Clyde Central/North/South' (REPD 4011 and 4178). These three units meter Clyde plus i
    "repd:3489": ["T_WHILW-1"],  # Whitelee
    "repd:4586": ["T_SOKYW-1"],  # South Kyle Wind Farm
    "repd:4386": ["T_KLGLW-1"],  # Kilgallioch wind farm
    "repd:4595": ["T_PNYCW-1"],  # Pen Y Cymoedd
    "repd:4597": ["T_STLGW-1", "T_STLGW-2", "T_STLGW-3"],  # Stronelairg Wind Farm
    "repd:4244": ["T_DOREW-1", "T_DOREW-2"],  # Dorenell Wind Farm (Previously Site A and B Scaut Hill)
    "repd:4028": ["T_GRIFW-1", "T_GRIFW-2"],  # Griffin Wind farm
    "repd:4059": ["T_FALGW-1"],  # Fallago Rig
    "repd:3440": ["T_CRYRW-2"],  # Crystal Rig Wind Farm Phase 2a
    "repd:4119": ["T_HRSTW-1"],  # Harestanes
    "repd:3116": ["T_BLLA-1"],  # Black Law
    "repd:3109": ["T_HADHW-1"],  # Hadyard Hill
    "repd:3258": ["T_ARCHW-1"],  # Arecleoch Windfarm
    "repd:4640": ["T_BHLAW-1"],  # Bhlaraidh (previously Balmacaan)
    "repd:3981": ["T_WHILW-2"],  # Whitelee Windfarm Extension Phase 1
    "repd:4676": ["T_FARR-1", "T_FARR-2"],  # Farr Wind Farm
    "repd:4431": ["T_WISTW-2"],  # Brochloch Rig (formerly Windy Standard II); medium: PSD 'Brockloch Rig 2 Windfarm' (Windy Standard II); bmUnitName 'Brockloch Rig 2 WF Exp A';
    "repd:4643": ["T_KPMRW-1"],  # Kype Muir Wind Farm
    "repd:3787": ["T_BEINW-1"],  # Beinneun
    "repd:7456": ["T_HAHAW-1", "T_HAGHW-2"],  # Hagshaw Hill (Repowering)
    "repd:4591": ["T_AKGLW-3"],  # Aikengall IIa Community Wind Farm
    "repd:6703": ["T_SAKNW-1"],  # Sandy Knowe Wind Farm
    "repd:6005": ["T_LIMKW-1"],  # Limekiln Wind Farm
    "repd:3502": ["T_ENHLW-1"],  # Enoch Hill
    "repd:3662": ["T_GORDW-1"],  # Gordonbush
    "repd:4269": ["T_DRSLW-1"],  # Dersalloch
    "repd:4628": ["T_KYPEW-1"],  # Kype Muir Wind Farm Extension
    "repd:4261": ["E_BRYBW-1"],  # Berry Burn
    "repd:3647": ["E_MOYEW-1"],  # Moy Wind Farm (2nd Application)
    "repd:4368": ["T_GLWSW-1"],  # Galawhistle
    "repd:4332": ["T_AKGLW-2"],  # Aikengall II, Wester Dod Community Wind Farm
    "repd:3260": ["T_MKHLW-1"],  # Mark Hill
    "repd:4120": ["T_CRMLW-1"],  # Corriemoillie
    "repd:4225": ["E_HBHDW-1"],  # Harburnhead Wind Farm
    "repd:4123": ["T_LCLTW-1"],  # Lochluichart
    "repd:4262": ["T_AFTOW-1"],  # Afton Wind Farm
    "repd:4371": ["T_GLNKW-1"],  # Glen Kyllachy Wind Farm
    "repd:4253": ["T_BLLA-2"],  # Black Law Extension - 1a
    "repd:5455": ["T_CUMHW-1"],  # Cumberhead Wind Farm
    "repd:3202": ["T_KILBW-1"],  # Kilbraur Windfarm
    "repd:3435": ["T_GORDW-2"],  # Gordonbush (extension)
    "repd:5393": ["T_DOUGW-1"],  # Douglas West and Dalquhandy Renewable Energy Project; medium: Code DOUGW (Douglas West); WIND 45 vs 45 MW (PN max 43). REPD name also says Dalquhandy: T
    "repd:4525": ["E_BTUIW-2"],  # Beinn an Tuirc Phase 2
    "repd:7562": ["T_WDRGW-1"],  # Windy Rig Wind Farm
    "repd:4337": ["E_ABRTW-1"],  # Auchrobert Wind Farm
    "repd:4605": ["E_BLARW-1"],  # Blary Hill Wind Farm; medium: Code BLARW (Blary); WIND 35 vs 35 MW (PN max 35); North Scotland GSP (Kintyre). bmUnitName
    "repd:4373": ["E_GFLDW-1"],  # Goole Fields
    "repd:4441": ["T_SANQW-1"],  # Sanquhar Community Windfarm
    "repd:4520": ["E_DALSW-1"],  # Dalswinton
    "repd:4157": ["E_HRHLW-1"],  # Hare Hill Extension
    "repd:4638": ["E_GLCHW-1"],  # Glenchamber Wind Farm
    "repd:4502": ["T_WHIHW-1"],  # Whiteside Hill
    "repd:4437": ["T_MYGPW-1"],  # Minnygap
    "repd:4645": ["E_ASLVW-1"],  # Assel Valley Wind Farm
    "repd:4073": ["T_TRLGW-1"],  # Tralorg Wind Farm
    "repd:4215": ["T_CRYRW-3"],  # Crystal Rig Wind Farm Phase III
    "repd:11034": ["T_COALB-1", "T_COALB-2", "T_COALB-3", "T_COALB-4", "T_COALB-5"],  # Coalburn Energy - Battery Storage
    "repd:9696": ["T_KILSB-1", "T_KILSB-2", "T_KILSB-3", "T_KILSB-4", "T_KILSB-5", "T_KILSB-6"],  # Kilmarnock South Substation - Battery storage
    "repd:10022": ["T_FERRB-1", "T_FERRB-2"],  # Kirkhaw Lane - Battery Storage Energy; medium: bmUnitName 'Ferrybridge BESS BMU-1/2' (SSE); OTHER; 152 vs 150 MW (PN +-75 each). Kirkhaw 
    "repd:7856": ["T_CLVHB-1", "T_CLVHB-2", "T_CLVHB-3", "T_CLVHB-4"],  # Cleve Hill Solar Project
    "repd:12725": ["T_PINFB-1", "T_PINFB-2", "T_PINFB-3", "T_PINFB-4"],  # National Grid Electricity Substation, Capenhurst Lane - Batt
    "repd:7088": ["E_DOLLB-1"],  # Dollymans Storage
    "repd:8037": ["T_ENDRB-1"],  # National Grid Enderby Substation
    "repd:8283": ["T_NTRVB-1"],  # Native River; medium: bmUnitName 'Native River' (Arenko); OTHER; 57 vs 57 MW (PN +-57); same transmission-loss z
    "repd:9626": ["T_RICHB-2"],  # Richborough Energy Park - Phase 2
    "repd:7907": ["T_BUSTB-1"],  # Bustleholme Substation
    "repd:8195": ["T_RICHB-1"],  # Richborough Energy Park
    "repd:11720": ["E_CLAYB-1"],  # Clay Tye Farm Phase 1 - Storage Facility
    "repd:11721": ["E_CLAYB-2"],  # Clay Tye Farm Phase 2 - Storage Facility
    "repd:7005": ["E_PILLB-1"],  # Pillswood Phase 1
    "repd:7360": ["E_PILLB-2"],  # Pillswood Phase 2
    "repd:8160": ["E_ARNKB-1"],  # Bloxwich Battery
    "repd:7155": ["E_CRSSB-1"],  # Land at Carnegie Road
    "repd:6502": ["T_CLVHS-1", "T_CLVHS-2"],  # Cleve Hill Solar Project
    "repd:8051": ["T_LARKS-1"],  # Larks Green Solar Farm
    "repd:16008": ["T_SUTBS-1"],  # Sutton Bridge Solar Farm
}

# Rows whose units also meter other rows: the units sit on the first row, and its capacity basis adds the others'.
ALSO: dict[str, list[str]] = {
    "repd:4011": ["repd:4178"],  # Clyde's three units also meter Clyde 2, a separate map item
    "repd:3981": ["repd:2757"],  # Whitelee Extension phase 1 and phase 2: one unit
    "repd:4253": ["repd:4580"],  # Black Law Extension 1a and 1b: one unit
    "repd:6005": ["repd:7708"],  # Limekiln and its extension: one unit
    "repd:3202": ["repd:2673"],  # Kilbraur and its Farlary extension: one unit
    "repd:4123": ["repd:4395"],  # Lochluichart and its extension: one unit
    "repd:3787": ["repd:3619"],  # Beinneun and its extension: one unit
    "dukes:Rheidol Hydro Scheme Gen 2": ["dukes:Rheidol Hydro Scheme Gen 3"],  # one unit for the whole Rheidol scheme
}
