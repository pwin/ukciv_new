# SemOps System findings from building ukciv (Phase 1)

Found with `semops-system` 0.35.0 (PyPI, Windows, Python 3.13) while building a 2.76 million-quad persistent
store: 30 version graphs, the largest 1.4 million triples. Each item says how it showed up and what ukciv does
about it now.

## HOLOS

1. **Patterns inside `GRAPH <g> { … }` seem to run in the order written.** On the built store, with `<g>` the
   latest graph (1.4 million triples):

   | Query body | Time |
   |---|---|
   | `GRAPH <g> { ?obs a cube:Observation ; ukv:area <A> ; ukv:period <P> ; ukv:gdp ?v }` | 6.6 s |
   | the same with `reorder=True` | 6.9 s |
   | the same BGP with `FROM <g>` | 0.13 s |
   | `GRAPH <g> { ?obs ukv:area <A> ; ukv:period <P> ; ukv:gdp ?v }` (no type triple) | 0.00 s |

   ukciv's queries now avoid a leading type pattern inside `GRAPH` (see `tests/test_graph.py`).

2. **A query inside `GRAPH <large graph>` has a fixed cost that grows with the graph.** On the GDP version
   graph (1.4 million triples), a `CONSTRUCT` over one period of one cube (1,805 triples out) took 0.50 s, and
   the whole cube (48,735 triples out) took 0.59 s. Batching the latest-graph build by period cost 75 s; one
   query per cube costs 24 s (`src/ukciv_kg/latest.py`).

3. **`CONSTRUCT` returned a duplicate triple.** One query returned 1,170,451 triples, of which 1,170,450 are
   distinct. The duplicated triple was one `<set> cube:observation <obs>` of 194,940. The pattern was
   `GRAPH <v> { <set> cube:observation ?obs . ?obs <d0> ?d0 ; <d1> ?d1 ; <d2> ?d2 . ?obs ?p ?o }` with the
   template `{ <set2> cube:observation ?obs . ?obs ?p ?o }`. A graph result should be a set. Loading
   deduplicates it, so only a count was wrong; ukciv counts distinct triples.

4. **The commit limit is reported as "corrupt store".** An update that inserts more than about 420,000 quads
   (an `INSERT … WHERE`, or `ADD` of a 1.4 million-triple graph) fails with
   `HolosError: corrupt store: a commit scope exceeded 4194304 buffered operations, …`. The advice that
   follows (use the bulk path) was right and easy to act on, but "corrupt store" reads as damage. It happened
   in a store about to be discarded, so I didn't check whether that store was actually harmed. ukciv now
   writes large graphs to N-Quads and loads them with `load(..., bulk=True)`. I haven't tested whether
   `DROP GRAPH` on a graph that size hits the same limit.

5. **`QuerySolution.to_dict()`** returns `xsd:integer` as `int` but `xsd:nonNegativeInteger` as `str`. Minor,
   but it caught a test out.

What worked well: persistent stores, the bulk N-Quads load (1.4 million quads in about 10 s, against 60 s
through `load_text` per graph), `default_graph=[...]` for resolving a consolidation at query time, and RDF 1.2
TriG.

## SHACL

6. **cube.link's `standalone-constraint-constraint.ttl` is refused.** The error is `invalid shapes graph: a
   sequence path needs at least two steps`, at line 232: `sh:path ( [ sh:inversePath meta:annotation ] )`.
   SHACL 1.0 §2.3.1.1 does require at least two members, so SemOps is right, and the fault is upstream in
   zazuko/cube-link. Other engines evidently accept it. Options: report it to Zazuko, or add a lenient mode
   that reads a one-step list as the step, with a warning. With that one path unwrapped by hand, the profile
   runs. `basic-cube-constraint.ttl` runs as published.

SHACL-SPARQL constraints (the consolidation rules), qualified value shapes and `sh:class` through
`rdfs:subClassOf` in the data graph all behaved as the specification says.

## Ontology checks

7. `semops check` on gist 14.1.0 alone gives 44 findings. ukciv's own findings were cleared by declaring the
   external classes it uses, and `tests/test_ontology.py` keeps them at zero.
