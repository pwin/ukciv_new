"""Area-code fixes shared by the UK sources."""

# Barnsley and Sheffield were recoded after a boundary change between them (2025). The map's districts (LAD
# December 2024) keep the old codes, so newer releases' codes are mapped back.
LAD_ALIASES = {"E08000038": "E08000016", "E08000039": "E08000019"}


def lad_code(code: str) -> str:
    return LAD_ALIASES.get(code, code)


# Scotland in the Price Index of Private Rents: Broad Rental Market Areas (S33…), each mostly a group of councils.
# This is each council's main BRMA by residents. `pipr` blends a council's rent from all the BRMAs its residents live
# in (from the official BRMA boundaries and data zone centroids) and fails if its main one differs from this table.
SCOTTISH_BRMA = {
    "S33000001": ["S12000033", "S12000034"],                            # Aberdeen and Shire
    "S33000002": ["S12000035"],                                         # Argyll and Bute
    "S33000003": ["S12000008", "S12000021", "S12000028"],               # Ayrshires
    "S33000004": ["S12000006"],                                         # Dumfries and Galloway
    "S33000005": ["S12000042", "S12000041"],                            # Dundee and Angus
    "S33000006": ["S12000045"],                                         # East Dunbartonshire
    "S33000007": ["S12000047"],                                         # Fife
    "S33000008": ["S12000005", "S12000014", "S12000030"],               # Forth Valley
    "S33000009": ["S12000049", "S12000011"],                            # Greater Glasgow
    "S33000010": ["S12000017", "S12000020", "S12000013", "S12000023", "S12000027"],  # Highland and Islands
    "S33000011": ["S12000036", "S12000010", "S12000019"],               # Lothian
    "S33000012": ["S12000050"],                                         # North Lanarkshire
    "S33000013": ["S12000048"],                                         # Perth and Kinross
    "S33000014": ["S12000038", "S12000018"],                            # Renfrewshire/Inverclyde
    "S33000015": ["S12000026"],                                         # Scottish Borders
    "S33000016": ["S12000029"],                                         # South Lanarkshire
    "S33000017": ["S12000039"],                                         # West Dunbartonshire
    "S33000018": ["S12000040"],                                         # West Lothian
}
