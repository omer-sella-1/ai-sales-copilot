# Problem Context

> Why this project exists, what problem it solves, and how success is measured

## Vision

An AI-powered sales orchestration layer that eliminates manual data gathering and provides real-time, stage-specific guidance to sales reps based on MEDDIC methodology.

## Problem Statement

### Current State (Before Closer Bot)

Sales teams face these critical challenges:

1. **Manual Context Gathering**: Sales reps waste 30-40% of their time jumping between tools
   - Salesforce for opportunity data
   - Gong for call transcripts
   - Klue for competitive intelligence
   - Clay for external enrichment
   - Multiple tabs, logins, and manual copy-paste

2. **Lack of Proactive Visibility**: Managers can't see deal health until it's too late
   - No early warning system for stalled deals
   - "Zombie deals" occupy pipeline without progress
   - Reactive fire-fighting instead of proactive coaching

3. **Inconsistent Methodology**: MEDDIC framework isn't consistently applied
   - Reps forget which signals to capture at each stage
   - Missing critical information leads to slow disqualification
   - No enforcement mechanism for process hygiene

4. **Context Loss**: Information scattered across disconnected systems
   - Call insights not linked to opportunities
   - Decisions made in emails/chats lost
   - Onboarding new reps requires tribal knowledge

### Desired State (With Closer Bot)

1. **Automated Context Synthesis**: Bot pulls data from all integrated tools automatically
2. **Proactive Intelligence**: Real-time alerts on deal health and missing signals
3. **Stage-Appropriate Guidance**: Just-in-time coaching delivered in Slack
4. **Faster Outcomes**: Both faster wins AND faster "no's"

## Core Value Propositions

### For Sales Reps
- **Time Saved**: 30-40% reduction in manual research time
- **Higher Confidence**: Know exactly what to do at each stage
- **Better Preparation**: Full context before every call
- **Less Admin Work**: Automated tracking and updates

### For Sales Managers
- **Early Warning System**: Proactive alerts on deal rot before it's too late
- **Pipeline Quality**: Real-time visibility into MEDDIC coverage
- **Coaching Efficiency**: Know where to focus attention
- **Data-Driven Decisions**: Understand what actually drives wins

### For the Organization
- **Higher Win Rate**: +15% expected increase through better execution
- **Improved Velocity**: 30% faster time to "No" (faster disqualification)
- **Process Consistency**: MEDDIC enforced across all opportunities
- **Scalable Onboarding**: New reps get automated coaching

## Success Metrics (North Star KPIs)

| KPI | Target Impact | Measurement Method |
|-----|--------------|-------------------|
| **Velocity (Time to Disqualify)** | 30% faster "No's" | Days from Qualification → Closed Lost |
| **Win Rate (Opp → Win)** | +15% increase | % of qualified opps that close |
| **Manager Visibility** | 50% reduction in "zombie deals" | Opps stalled >14 days without activity |
| **Rep Satisfaction** | eNPS +20 points | Quarterly survey on time saved |
| **Context Accuracy** | 85% relevance | Rep feedback: "This info is useful" |
| **Channel Engagement** | 70% active usage | ≥3 messages per rep per opp |

## Strategic Positioning

### What This Is NOT

- ❌ Another dashboard or reporting tool
- ❌ A replacement for Salesforce
- ❌ A passive data warehouse
- ❌ A notification spammer

### What This IS

- ✅ An **active participant** in the sales process
- ✅ Pushes information to reps (vs. pull-based searches)
- ✅ Provides just-in-time coaching (vs. post-mortem analysis)
- ✅ Enforces process hygiene (vs. hoping reps remember)
- ✅ A **copilot** that makes reps more effective

## Key Assumptions to Validate

These assumptions must be tested in each phase:

1. **Engagement Assumption**: Sales reps will actively use bot-created Slack channels
   - Risk: Channel fatigue, notification overload
   - Validation: Track message counts, user surveys

2. **Methodology Assumption**: MEDDIC framework is consistently followed (or bot can enforce it)
   - Risk: Reps resist process changes
   - Validation: MEDDIC field completion rates

3. **Data Quality Assumption**: Gong transcripts contain extractable MEDDIC signals
   - Risk: Calls too informal or don't ask MEDDIC questions
   - Validation: AI extraction accuracy metrics

4. **Trigger Reliability**: Salesforce stage gates trigger reliably
   - Risk: Reps skip stages or change stages incorrectly
   - Validation: Webhook delivery success rate

5. **Manager Action Assumption**: Managers will act on escalation alerts
   - Risk: Alert fatigue or lack of bandwidth
   - Validation: Response time to critical alerts

## User Personas

### Primary: Account Executive (Rep)
- **Goals**: Close more deals, spend less time on admin
- **Pain Points**: Too many tools, unclear next steps, manual research
- **Usage Pattern**: Checks Slack channel before calls, responds to bot suggestions

### Secondary: Sales Manager
- **Goals**: Pipeline visibility, early intervention on at-risk deals
- **Pain Points**: Lack of real-time insights, firefighting mode
- **Usage Pattern**: Reviews daily digest, responds to escalations

### Tertiary: Sales Operations
- **Goals**: Data hygiene, process consistency, tool ROI
- **Pain Points**: Poor CRM data quality, tool sprawl
- **Usage Pattern**: Monitors system health, configures integrations

## Competitive Landscape

**Direct Competitors**: Clari, Gong Engage, Revenue.io
- Focus: Forecasting and conversation intelligence
- Gap: Not MEDDIC-native, limited orchestration

**Indirect Competitors**: Slack workflows, Zapier automation
- Focus: Generic automation
- Gap: No sales intelligence, no AI analysis

**Our Differentiation**:
- MEDDIC-first design
- Proactive orchestration (not just passive data)
- Context continuity across stages
- AI-powered next steps (not just data aggregation)

## Related Documentation

- [architecture.md](architecture.md) - How the system implements this vision
- Project phases: `../../closer-bot-docs/`

---
Last updated: 2026-02-10
