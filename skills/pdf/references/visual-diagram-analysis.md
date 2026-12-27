# Visual analysis of diagrams in PDFs

Use this for flowcharts, process chains (SAP BW, SSIS, Airflow, Informatica exports), architecture diagrams, lineage maps, org charts, and network topologies.

## Method

1. **Triage**: `pdftool.py info file.pdf --pages-detail`. A page with images but few characters is a picture; only vision can read it. A page with many short words and drawings is a vector diagram, so `text --words` gives exact node labels.
2. **Render**: `render --dpi 150 --sheet` for the overview. For dense areas, use `--clip x0,y0,x1,y1 --dpi 220` (coordinates come from `text --words`).
3. **Inventory nodes**: list every box or step with its label, type and page. With a text layer, take the label from `text --words` and group words by `block`/`line` and position. Without one, read the label from the image.
4. **Edges**: read the arrows visually and write each one as `source -> target [condition]`. For vector PDFs, `page.get_drawings()` (PyMuPDF) gives the line and path coordinates. A line whose endpoints sit near two node boxes is an edge; arrowheads show direction.
5. **Structure**: build the graph and check it.
   - Cycles: a DAG has none.
   - Start nodes (no incoming edges) and end nodes (no outgoing edges).
   - Orphan nodes.
   - Parallel branches (one node fans out to several) and joins (AND/OR merge).
6. **Validate**: compare the node and edge counts with the picture once more. Mark anything unreadable as `[unclear]`; never guess.
7. **Outputs** (pick what the user needs):
   - Inventory table: Excel or CSV via openpyxl.
   - Dependency matrix.
   - JSON graph: `{nodes:[{id,label,type,page}], edges:[{from,to,condition}]}`.
   - Mermaid or draw.io redraw. Use the `drawio-aws-diagram` or `aws-topology-house-style` skill for AWS targets.
   - Written assessment.

Separate three kinds of statement in every report: **seen in the PDF**, **inferred** (say why), **unknown** (runtime, volume and internal logic are usually not in a diagram).

## Checklist: SAP BW process chain

For each node, record:

- Process name and technical name.
- Process type: start, DTP, InfoPackage, ABAP program, ADSO activation, delete PSA, index rebuild, OR/AND/XOR collector, local chain, decision, interrupt.
- Source and target objects: DataSource, ADSO, InfoCube, CompositeProvider, open hub.

For the chain as a whole:

- Sequence vs parallel paths; the conditions on edges (green = success, red = error, black = always).
- Local or meta chains called inside (nested chains); treat each as its own sub-graph.
- Start variant: scheduled time or event, if shown.
- Bottleneck candidates: long serial runs, one collector waiting on many branches, repeated full loads, ABAP steps.
- Failure points: steps without an error path, and error paths that end in nothing.
- Data lineage: source system -> DataSource -> staging ADSO -> reporting objects.
- Modernisation mapping:
  - InfoPackage/DataSource -> ingestion (AWS Glue / Databricks Lakeflow Connect / AppFlow / OData extract).
  - Staging ADSO -> Bronze; transformation DTPs -> Silver (dbt / Spark / Redshift SQL); reporting ADSO/CompositeProvider -> Gold.
  - Collectors and chain logic -> orchestrator (Databricks Workflows / Step Functions / Airflow / Rundeck).

## Checklist: architecture diagram

- Components with their category (source, ingest, storage, compute, serving, security, network).
- Boundaries: account, VPC, subnet, on-prem, region.
- Flows with direction and protocol where labelled.
- Gaps: no backup/DR, single points of failure, public exposure, missing monitoring.
- If it is an AWS diagram, check the icons against the R24 guideline (`aws-architecture-icons` steering).
