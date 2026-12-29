# SemOps System findings from building ukciv

Found with `semops-system` 0.35.0 (PyPI, Windows, Python 3.13) while building a 2.76 million-quad persistent
store: 30 version graphs, the largest 1.4 million triples. Each item says how it showed up and what ukciv does
about it now. Item 6, found in Phase 2, gave wrong answers and is fixed in SemOps System 0.37.1; the others are
about speed and wording. Each HOLOS item is filed as a SemOps System issue, named in its heading.

## HOLOS

1. **Patterns inside `GRAPH <g> { … }` seem to run in the order written** (pwin/SemopsSystem#157). On the
   built store, with `<g>` the latest graph (1.4 million triples):

   | Query body | Time |
   |---|---|
   | `GRAPH <g> { ?obs a cube:Observation ; ukv:area <A> ; ukv:period <P> ; ukv:gdp ?v }` | 6.6 s |
   | the same with `reorder=True` | 6.9 s |
   | the same BGP with `FROM <g>` | 0.13 s |
   | `GRAPH <g> { ?obs ukv:area <A> ; ukv:period <P> ; ukv:gdp ?v }` (no type triple) | 0.00 s |

   ukciv's queries now avoid a leading type pattern inside `GRAPH` (see `tests/test_graph.py`).

2. **A query inside `GRAPH <large graph>` has a fixed cost that grows with the graph** (also #157). On the GDP
   version graph (1.4 million triples), a `CONSTRUCT` over one period of one cube (1,805 triples out) took
   0.50 s, and the whole cube (48,735 triples out) took 0.59 s. Batching the latest-graph build by period cost
   75 s; one query per cube costs 24 s (`src/ukciv_kg/latest.py`).

3. **`CONSTRUCT` returned a duplicate triple** (#156). One query returned 1,170,451 triples, of which
   1,170,450 are distinct. The duplicated triple was one `<set> cube:observation <obs>` of 194,940. The
   pattern was `GRAPH <v> { <set> cube:observation ?obs . ?obs <d0> ?d0 ; <d1> ?d1 ; <d2> ?d2 . ?obs ?p ?o }`
   with the template `{ <set2> cube:observation ?obs . ?obs ?p ?o }`. A graph result should be a set. Loading
   deduplicates it, so only a count was wrong; ukciv counts distinct triples.

4. **The commit limit is reported as "corrupt store"** (#155). An update that inserts more than about 420,000
   quads (an `INSERT … WHERE`, or `ADD` of a 1.4 million-triple graph) fails with `HolosError: corrupt store:
   a commit scope exceeded 4194304 buffered operations, …`. The advice that follows (use the bulk path) was
   right and easy to act on, but "corrupt store" reads as damage. It happened in a store about to be
   discarded, so I didn't check whether that store was actually harmed. ukciv now writes large graphs to
   N-Quads and loads them with `load(..., bulk=True)`. I haven't tested whether `DROP GRAPH` on a graph that
   size hits the same limit.

5. **`QuerySolution.to_dict()`** (#154) returns `xsd:integer` as `int` but `xsd:nonNegativeInteger` as `str`.
   Minor, but it caught a test out.

6. **Aggregates over a join under `FROM` come back empty** (#153, fixed in 0.37.1). With the data in a named
   graph and the query's default graph set by `FROM`, any aggregate over two or more joined patterns gives 0,
   or an unbound value, with no error. The same query inside `GRAPH`, or with `default_graph=[...]`, is right,
   and so are the rows without the aggregate. The Python package and `semops-wasm-node` 0.35.0 behave the
   same. Minimal repro:

   ```python
   st = so.holos.Store()
   st.load_text('''<http://x/o1> <http://x/value> "5"^^<http://www.w3.org/2001/XMLSchema#integer> <http://x/g> .
   <http://x/o2> <http://x/value> "7"^^<http://www.w3.org/2001/XMLSchema#integer> <http://x/g> .
   <http://x/o1> <http://x/period> <http://x/p1> <http://x/g> .
   <http://x/o2> <http://x/period> <http://x/p2> <http://x/g> .''', format="nquads")
   W = "?o <http://x/period> ?p ; <http://x/value> ?v"
   st.query(f"SELECT (SUM(?v) AS ?x) FROM <http://x/g> WHERE {{ {W} }}")              # 0, should be 12
   st.query(f"SELECT (SUM(?v) AS ?x) WHERE {{ GRAPH <http://x/g> {{ {W} }} }}")       # 12
   st.query(f"SELECT (SUM(?v) AS ?x) WHERE {{ {W} }}", default_graph=["http://x/g"])  # 12
   ```

   `COUNT(*)`, `COUNT(?o)`, `SUM`, `MAX`, `SAMPLE` and `GROUP_CONCAT` all fail this way, and `GROUP BY` gives no
   groups. A single pattern is fine. Adding any `FILTER NOT EXISTS { … }` to the group makes the result right,
   which is how two of ukciv's Phase 1 acceptance queries passed by accident: without their filter, the sum of
   the regions' GDP was 0. Until 0.37.1, ukciv read data with `GRAPH` in every query that aggregates, and a test
   enforced it.

   **Fixed in 0.37.1.** Two of the engine's fast paths, aggregates over a join and `SELECT DISTINCT ?p`, read
   the default graph instead of the dataset `FROM` makes. They now leave such a query to the evaluator. ukciv
   requires 0.37.1, the repro above is a plain test in `tests/test_queries.py` (it was the strict expected
   failure), and the `GRAPH`-only rule is gone. The queries written under it still use `GRAPH` and are right
   either way.

   In the same Phase 2 work, `FROM <g>` was the faster form for queries that don't aggregate: a 34,000-row
   pattern took 0.8 s with `FROM ukg:latest` and 2.9 s inside `GRAPH ukg:latest`, which fits items 1 and 2.

What worked well: persistent stores, the bulk N-Quads load (1.4 million quads in about 10 s, against 60 s
through `load_text` per graph), `default_graph=[...]` for resolving a consolidation at query time, and RDF 1.2
TriG.

## SHACL

7. **cube.link's `standalone-constraint-constraint.ttl` is refused.** The error is `invalid shapes graph: a
   sequence path needs at least two steps`, at line 232: `sh:path ( [ sh:inversePath meta:annotation ] )`.
   SHACL 1.0 §2.3.1.1 does require at least two members, so SemOps is right, and the fault is upstream in
   zazuko/cube-link. Other engines evidently accept it. Options: report it to Zazuko, or add a lenient mode
   that reads a one-step list as the step, with a warning. With that one path unwrapped by hand, the profile
   runs. `basic-cube-constraint.ttl` runs as published.

SHACL-SPARQL constraints (the consolidation rules), qualified value shapes and `sh:class` through
`rdfs:subClassOf` in the data graph all behaved as the specification says.

## Ontology checks

8. `semops check` on gist 14.1.0 alone gave 44 findings on 0.35.0. On 0.37.2 it gives 301: the same 44, and
   257 Info findings from the reasoning checks SemOps has run since 0.36.0. 256 name the axioms that take gist
   outside OWL 2 EL, QL and RL (REA-010 to REA-012), and one says that a DL reasoner would be needed to decide
   the rest (REA-022). ukciv's own findings were cleared by declaring the external classes it uses, and
   `tests/test_ontology.py` keeps them at zero, apart from three profile findings: `attributionStatement`'s
   range is `rdf:langString`, which OWL 2 DL has and the profiles leave out.
