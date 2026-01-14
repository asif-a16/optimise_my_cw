# Architecture Overview

## High-Level Architecture

![High-level system architecture](architecture.png)

## Separation of Concerns

External systems such as Scientia or Blackboard interact with the service
via lightweight adapters that translate their data into the API format.
The FastAPI layer exposes a stable web interface and relies on Pydantic
models for validation. All scheduling logic is contained within a
framework-agnostic scheduler core, with scheduling strategies isolated
behind a strategy interface.
