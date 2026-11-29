# Kids YouTube Automation — Claude 8-Agent System

This repository is being rebuilt around Claude Code subagents.

## Agents
1. Research Agent — topic discovery and trend evidence.
2. Competitor Agent — analysis of public YouTube metadata and engagement.
3. Script Agent — original, child-safe scripts and storyboards.
4. Creator Agent — character, scene, and video generation through configured, officially supported providers.
5. Editor Agent — voice, music, subtitles, timing, and assembly.
6. Quality Agent — technical and content quality gates.
7. Approval Agent — prepares a review package and waits for human approval.
8. Publisher Agent — YouTube publishing only after explicit approval.

The Main Orchestrator and project rules are in `CLAUDE.md`. Agent definitions are in `.claude/agents/`.

## Start
Open this repository in Claude Code (cloud or local) and ask it to inspect `CLAUDE.md`, validate the agent definitions, and implement the orchestration skeleton with tests.

## Important limitations
- Agent definitions provide roles and instructions; they are not a deployed, always-running cloud service by themselves.
- Video generation requires a configured provider with an official API and valid credentials. Claude Code does not magically provide unlimited video generation.
- Persistent unattended runs require a hosted runtime/scheduler and storage.
- YouTube publishing remains disabled until the user explicitly approves the exact final video and channel.
- Never commit API keys, OAuth tokens, or other secrets. Use the cloud environment's secret manager.

## Current rebuild status
Legacy generators and GitHub Actions workflows were removed to prevent accidental overlap. The next implementation stage is the tested orchestration skeleton and provider integrations.
