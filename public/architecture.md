# Architecture Overview

## High-Level Architecture
```mermaid
graph TD
  n1["External Systems (Scientia, Blackboard, Other Dept. Systems)"];
  n2[Integration Adapter];
  n3["FastAPI Service (API Layer)"];
  n4["Pydantic Models (Validation)"];
  n5[Scheduler Core];
  n6[Scheduling Strategy];
  n7[Schedule Result];
  n1 --> n2 --> n3 --> n4 --> n5 --> n6 --> n7;
```

## Separation of Concerns

External systems such as Scientia or Blackboard interact with the service
via lightweight adapters that translate their data into the API format.
The FastAPI layer exposes a stable web interface and relies on Pydantic
models for validation. All scheduling logic is contained within a
framework-agnostic scheduler core, with scheduling strategies isolated
behind a strategy interface.
