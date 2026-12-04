# PRIMORA Visual Editor Contract

**Status:** Proposed architecture, draft 0.1  
**Invariant:** Visual editing is another representation of PRIMORA source, not another language.

## 1. Purpose

The visual editor allows learners to construct programs by arranging and connecting nodes. The resulting program must have exactly the same semantics as a text-authored .pri file.

The visual editor must share grammar, AST schema, semantic validation, evaluator/compiler, diagnostics and language versioning. It must not maintain a separate evaluator.

## 2. Authoring pipeline

~~~text
Text source -> Text parser -> Canonical AST <- Graph serializer <- Visual graph
                                  |
                             AST validation
                                  |
                            Shared evaluator
~~~

For source display:

~~~text
Canonical AST -> Canonical printer -> .pri source
~~~

Switching modes must preserve the same semantic program.

## 3. Separate semantic and presentation data

The executable AST stores program meaning. Editor graph data stores presentation state.

Illustrative envelope:

~~~json
{
  "program": {
    "kind": "Program",
    "version": "1",
    "body": []
  },
  "editor": {
    "version": "1",
    "nodes": [],
    "viewport": {"x": 0, "y": 0, "zoom": 1}
  }
}
~~~

This is a conceptual example, not an implemented project file format.

Editor metadata may contain stable visual IDs, node positions, dimensions, selection, collapse state, zoom, pan, wire routing, comments, annotations and grouping. It must never change execution. It should be safe to discard and regenerate.

## 4. v0.1 node mapping

| AST node | Visual representation |
|---|---|
| Program | Workspace / program root |
| Show | Output node |
| Ask | Input node with prompt and target |
| Set | Assignment node |
| If | Conditional with condition and two branches |
| Repeat | Repeat node with count and body |
| Literal | Value socket/node |
| Identifier | Variable reference |
| UnaryExpression | Unary operator node |
| BinaryExpression | Operator node with left/right inputs |

Sockets must reflect AST roles. A Show node accepts an expression, not an arbitrary statement. If has one condition and two statement branches. Graph validation rejects missing, duplicate or incompatible connections.

## 5. Graph invariants

- Exactly one program root.
- Every statement belongs to exactly one statement sequence.
- Expression sockets have defined cardinality.
- Required inputs cannot be disconnected in a runnable graph.
- Cycles are rejected unless a future language construct explicitly supports them.
- Traversal and serialisation are deterministic.
- Visual IDs are not language identifiers.
- Statement order changes only through explicit reordering.
- Deleting a connected node must not silently delete unrelated logic.

## 6. Round-trip correctness

~~~text
AST -> Graph -> AST' must preserve semantics
Source -> AST -> Source' -> AST' must preserve semantics
~~~

Canonical AST JSON may be normalised for comparison. Source formatting need not be byte-identical, but reparsing regenerated source must produce the same semantic AST.

Tests must include every node, nested blocks, escapes, precedence, missing sockets, cycles, unknown node kinds, version migration and source diagnostics.

## 7. Text/visual conflict handling

When text changes:
1. Parse the new source.
2. If valid, replace semantic AST and regenerate graph state where possible.
3. If invalid, preserve the user's text and show diagnostics.
4. Do not silently execute an older AST as if it represented current text.
5. Mark graph view stale until source parses.

When graph changes:
1. Validate graph structure.
2. Serialise to AST.
3. Validate AST.
4. Run semantic checks.
5. Print source.
6. Execute only on explicit user request and after permission checks.

## 8. Accessibility and learning

Provide text equivalents, keyboard navigation and screen-reader support. Never encode meaning only by colour. Use the same node names as the language reference. Provide beginner and advanced palettes. Keep generated source visible and editable. Explain invalid connections using language terminology.

## 9. Security

The visual editor is not a security boundary. Imported graph data and AST JSON are untrusted. Validate size, nesting and schema; treat labels and annotations as untrusted text. AI-generated graphs require review and validation. AI must not grant capabilities or execute programs automatically.

## 10. Delivery sequence

1. Finalise AST v1 validator.
2. Build canonical AST-to-source printer.
3. Build AST-to-graph projection.
4. Build graph-to-AST serializer.
5. Add round-trip tests.
6. Integrate visual editor into Studio.
7. Add undo/redo and metadata persistence.
8. Add advanced graph features only when they map to language constructs.

The visual editor is incomplete until round-trip tests prove that it cannot create a second incompatible interpretation.
