# RackNerd routing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Route Google, YouTube and existing AI services to the user's imported RackNerd-SanJose node in Shadowrocket Config mode.

**Architecture:** Keep credentials and the per-node Hong Kong 04 proxy-chain setting in Shadowrocket. Generated public configs select only the exact imported RackNerd node, without silently falling back to other exits. Preserve unrelated rules. Update the builder, standalone module and generated artifact together.

**Tech Stack:** Python standard library, unittest, Shadowrocket configuration/module text.

The referenced superpowers executor skills are unavailable; execute in this chat without delegation.

- [x] Recover the requested empty checkout from origin/main, leaving other clones untouched.
- [x] Update builder groups/rules and matching personal module policies.
- [x] Add tests for fixed exit, YouTube priority, AI coverage and preservation of unrelated rules.
- [x] Regenerate the published artifact without unrelated upstream refresh; verify repeatable generation.
- [x] Document import name, manual proxy-chain persistence, DNS boundaries, device validation and rollback.
- [x] Run the complete test suite and inspect the diff. Keep remote publication separate from local preparation.
