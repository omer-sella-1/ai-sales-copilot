# Closer Bot - Project Overview

## Vision

An AI-powered sales orchestration layer that eliminates manual data gathering and provides real-time, stage-specific guidance to sales reps based on MEDDIC methodology.

## Problem Statement

**Current State:**
- Sales reps manually gather context from multiple tools (SFDC, Gong, Klue, Clay)
- Managers lack visibility into deal health until it's too late
- Missing MEDDIC signals lead to slow disqualification
- Reps don't know which collateral/playbooks to use at each stage

**Desired State:**
- Automated context synthesis from integrated tech stack
- Proactive alerts on deal health and missing signals
- Stage-appropriate guidance delivered in Slack
- Faster wins AND faster "no's"

## Core Value Propositions

1. **For Sales Reps:** Time saved from manual research + higher confidence in deal execution
2. **For Sales Managers:** Early warning system for deal rot + visibility into pipeline quality
3. **For the Organization:** Higher win rate + improved velocity + data-driven process

## Success Metrics (North Star KPIs)

| KPI | Target Impact | Measurement |
|-----|--------------|-------------|
| **Velocity (Time to Disqualify)** | 30% faster "No's" | Days from Qualification → Closed Lost |
| **Win Rate (Opp → Win)** | +15% increase | % of qualified opps that close |
| **Manager Visibility** | 50% reduction in "zombie deals" | Opps stalled >14 days without activity |
| **Rep Satisfaction** | eNPS +20 points | Quarterly survey on time saved |

## Strategic Positioning

This is NOT just another dashboard or reporting tool. It's an **active participant** in the sales process that:
- Pushes information to reps (vs. pull-based searches)
- Provides just-in-time coaching (vs. post-mortem analysis)
- Enforces process hygiene (vs. hoping reps remember)

## Technology Stack Integration

The bot sits as an orchestration layer connecting:

```
┌─────────────────────────────────────────────────────────┐
│                     CLOSER BOT                           │
│              (Orchestration & Intelligence)              │
└────┬─────────┬─────────┬─────────┬──────────┬──────────┘
     │         │         │         │          │
     ▼         ▼         ▼         ▼          ▼
  ┌────┐   ┌────┐   ┌────┐   ┌────┐     ┌────────┐
  │SFDC│   │Gong│   │Klue│   │Clay│     │Website │
  │    │   │    │   │    │   │    │     │Analytics│
  └────┘   └────┘   └────┘   └────┘     └────────┘
     │         │         │         │          │
     └─────────┴─────────┴─────────┴──────────┘
                       │
                       ▼
                  ┌────────┐
                  │ Slack  │
                  │(Output)│
                  └────────┘
```

## Key Assumptions to Validate

1. Sales reps will engage with bot-created Slack channels
2. MEDDIC framework is consistently followed (or bot can enforce it)
3. Gong transcripts contain extractable MEDDIC signals
4. Stage gates in SFDC trigger reliably
5. Managers will act on escalation alerts

## Next Steps

See individual phase documentation for detailed breakdown.
