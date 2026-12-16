# Draft message to the author of ukciv

Not sent. Edit before sending.

---

Subject: Building a knowledge graph from ukciv's sources

Hi Christian,

Thanks again for pointing me at the Almanac and the source zip. I've started building a knowledge graph
from the data behind ukciv. It's RDF, versioned release by release, with every figure traced back to the
downloaded file and its checksum. Your pipeline made this much easier than it would otherwise have been:
`sources.json` and the per-source modules already do most of the hard work, and I'm reusing the modules
(at a pinned copy of ukciv-source.zip) rather than rewriting them. The project is private for now, but I'd
like to publish it in time, so I have a few questions.

1. **May I republish your own derived and hand-made data?** I don't mean the publishers' figures, which
   carry their own licences. I mean things your build adds:
   - the split of district figures across travel to work areas
   - the hand placements of ports
   - the matching of BM units to power stations in `_bmu_sites.py`
   - the selection rules for wonders and resources
   - the area-code fixes.

   The code is MIT, but I couldn't find a licence for that data. Would you be happy for it to go out with
   attribution, and under which licence (CC BY 4.0, say)?
2. **Is one World Heritage Site left out on purpose?** `heritage.py` lists 31 sites, but `wonders.json`
   has 30. The one missing is The Great Spa Towns of Europe (UNESCO 1613), whose UK part is Bath, so it
   may be deliberately folded into the City of Bath.
3. **A small GDP note.** The districts' GDP sums to £1m less than the regions' (£2,858,866m against
   £2,858,867m). That's just the ONS rounding each district to £1m, but it means a "sums exactly" check
   only holds at region level.
4. **The median ages leave out everyone aged 90 and over.** `ons_mye.py` reads MYE2's oldest column as
   `"90+"`, but the workbook's header is `"90 and over"`, so that column reads as missing and those
   residents count as 0. Every district's median age comes out 0.1 to 0.8 years too low: Hartlepool shows
   41.0, where the full distribution gives 41.4. Reading the column as `f"{OLDEST} and over"` fixes it.
5. **Would versioned source archives work for you?** I pin ukciv-source.zip by its sha256, so a new archive
   shows up as a change. If you ever tag versions or keep a short changelog, that would help me follow your
   updates.
6. **Later, if it's of interest:** the graph keeps history the map doesn't (ASHE back to 2002, house prices
   back to 1995, every REPD quarter). It could one day generate `web/data` with a time series behind it.
   There's no expectation; I just wanted to mention it.

Best wishes,

[name]
