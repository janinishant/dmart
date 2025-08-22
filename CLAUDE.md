# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Status


## Development Commands


IMPORTANT:

Use Test driven Development approach.
The server and the frontend log everything into the dev.log file.
Use the make tail-log command to read the log file.
Never stop the server! It keeps running. It auto compiles and auto reloads. It does log to dev.log
If you fail to run the Makefile, you have to remember that you have to run it from the top-level directory.

## Architecture

### elocatalog (go)

This is the component that read log records from log files of services and strictly focuses error logs. The component will first based on existing log records, will infer what is the ERROR log pattern. The goal of this component is to give application owners, a catalogue of all the different types of errors that are occurring in their service. We will capture statistics like how often does this error occur and the frequency of these errors. We will be using drain3 algorithm.

This component will read live log records via open telemetry collector. However, for development, lets build an offline interface as well that accepts log records via REST API. 

Single binary using Chi router with standard HTTP stack
API endpoints under /api/

### Database 

Postgres

## Code Style Guidelines

- NEVER use single character variable names (avoid: i, j, k, t, e, w, r, h)
- ALWAYS use descriptive, readable variable names that clearly indicate purpose
- Examples of good naming:
  - Use `index` instead of `i`
  - Use `error` or `err` instead of `e` 
  - Use `writer` instead of `w`
  - Use `request` instead of `r` or `req`
  - Use `handler` instead of `h`
  - Use `timestamp` or `parsedTime` instead of `t`
- We prioritize readable, self-documenting code over brevity
- Prefer using uv over pip for tooling.

## Getting Started

When initializing a new project in this directory, consider:
- Determining the technology stack and framework
- Setting up appropriate build tools and package management
- Establishing project structure and conventions
- Configuring testing framework and linting tools

Once a project is initialized, update this file with:
- Build, test, and development commands
- Architecture overview and key design decisions
- Project-specific conventions and patterns