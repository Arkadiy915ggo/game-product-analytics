# Diagram Index

Store feature-specific diagrams under `10 Design/Features/<feature>/diagrams/`. Keep shared diagrams here. Link every diagram from its feature design and explain whether it describes intended or implemented behavior.

Use Mermaid for small version-friendly diagrams, Canvas for exploration and Excalidraw for visual design. Commit the editable source; keep referenced attachments beside the diagram. Never place the only copy in the generated `doc/` mirror.

```mermaid
flowchart LR
    Design[Feature design] --> Epic[Epics]
    Epic --> Task[Task notes]
    Task --> Board[Kanban focus]
    Board --> Agent[Agent workspace]
    Agent --> Code[Implementation and nearby docs]
    Code --> PR[Reviewed PR]
    PR --> Main[Merge to main]
```
