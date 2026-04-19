---
name: multimodal_repair
description: Multi-modal repair assessment skill for property maintenance
version: "1.0"
---

# Multimodal Repair Assessment Skill

Analyze uploaded repair images to extract structured fault information.

## Capabilities
- Fault classification (plumbing, electrical, structural, etc.)
- Severity assessment (minor, moderate, severe, critical)
- Required tools identification
- Estimated repair duration

## Input
- Image URL(s) of the damaged area
- Optional text description from the reporter

## Output
- Structured JSON with fault_category, severity, required_tools, estimated_duration
