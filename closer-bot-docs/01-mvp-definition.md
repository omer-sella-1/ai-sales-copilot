# Phase 1: Opportunity Context Hub

## Phase Philosophy: "Single Source of Truth Per Opportunity"

Create one persistent Slack channel per opportunity that serves as the centralized hub for all context, discussion, and guidance throughout the sales cycle.

## Phase 1 Scope: Full Opportunity Lifecycle

### What We're Building

**Trigger 1: Opportunity Opens (any stage)**

**Actions:**
1. ✅ Create private Slack channel: `#opp-[AccountName]-[Date]`
2. ✅ Invite: Opportunity Owner + Their Manager
3. ✅ Post comprehensive "Context Blast" with @here/@channel mention:
   - **Account History:** All SFDC contacts, past opportunities, relationship timeline
   - **Recent Activity:** Gong calls summary + emails sent (last 90 days)
   - **Current MEDDICC Status:** Gaps for current stage
   - **Suggested Next Steps:** 3-5 specific actions to advance the deal
   - **Required Data:** What's needed to move to next stage

**Trigger 2: Stage Change**

**Actions:**
1. ✅ **Ingest Channel Conversation** (Active Analysis):
   - Extract decisions made by rep/manager
   - Identify blockers mentioned
   - Capture action items discussed
   - Note concerns raised (e.g., "CFO worried about pricing")
2. ✅ **Fetch Fresh Data:**
   - New Gong calls since last update
   - SFDC field changes
   - New contacts added
3. ✅ **Post Smart Update** with @here/@channel:
   - **What Changed:** Stage progression + key SFDC updates
   - **Context Continuity:** Reference previous decisions/blockers from channel
   - **New MEDDICC Requirements:** What's needed for THIS stage
   - **Updated Next Steps:** Prioritized based on channel insights

**Manual Components (not automated yet):**
- Rep manually updates MEDDIC fields in SFDC
- No automated deal health scoring
- No automated manager escalations

### What We're NOT Building (Yet)

❌ Clay enrichment (external data sources)
❌ Klue battlecard injection (competitive intelligence)
❌ Website analytics integration (intent signals)
❌ Automated deal health scoring
❌ Automated manager escalations
❌ Advanced MEDDIC extraction (basic keyword matching is fine for Phase 1)

## Phase 1 Success Criteria

**Quantitative:**
- 90% of new opps get a channel created within 5 minutes
- 70% of reps actively use the channel (post ≥3 messages)
- Context accuracy: 85% of info is relevant (rep survey)
- Stage update latency: <2 minutes from SFDC stage change

**Qualitative:**
- 10+ sales reps use it for 4 weeks
- Collect feedback via 1:1 interviews
- At least 7/10 reps say: "This saves me time and keeps me organized"
- Managers report better visibility into deal progress

## Phase 1 Technical Architecture

```
┌──────────────────────────────────────────────────────────┐
│  SFDC Webhooks                                           │
│  - Opportunity Created (any stage)                       │
│  - Opportunity Stage Changed                             │
└────────────────┬─────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────┐
│  Orchestration Service (Python/Node)                     │
│  - Route: New Opp vs Stage Change                        │
│  - Idempotency: Check if channel exists                 │
└────────────────┬─────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────┐
│  Context Gathering (Parallel Fetch)                      │
│  ├─ SFDC: Contacts, history, fields                      │
│  ├─ Gong: Calls + transcripts, emails                    │
│  └─ Slack: Channel message history (if stage change)     │
└────────────────┬─────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────┐
│  AI Analysis Layer (LLM)                                 │
│  ├─ Summarize account history                            │
│  ├─ Extract key points from Gong                         │
│  ├─ Analyze Slack conversation (decisions/blockers)      │
│  ├─ Identify MEDDICC gaps for current stage              │
│  └─ Generate prioritized next steps                      │
└────────────────┬─────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────┐
│  Slack Output                                            │
│  - Create channel (if new opp)                           │
│  - Invite owner + manager                                │
│  - Post context message with @here/@channel              │
│  - Store channel_id ↔ opp_id mapping                     │
└──────────────────────────────────────────────────────────┘
```

### Key Technical Components

**1. Channel-Opportunity Mapping Database**
- Store: `channel_id`, `opp_id`, `created_at`, `last_updated`
- Prevents duplicate channel creation
- Enables fast lookups on stage changes

**2. Conversation Analysis Engine**
- Parse Slack messages from channel
- Extract structured data:
  - Decisions: "We agreed to focus on X"
  - Blockers: "CFO concerned about Y"
  - Action items: "Follow up with Z by Friday"
  - Sentiment: Positive/neutral/negative momentum

**3. MEDDICC Template Engine**
- Stage-specific templates (config-driven)
- Gap detection logic
- Required data checklists

**4. LLM Prompt Library**
- Initial context blast prompt
- Stage update prompt (with continuity)
- Conversation analysis prompt
- Next steps generation prompt

## Phase 1 Timeline Estimate

**Week 1-2: Foundation**
- Set up SFDC webhooks (opp created + stage changed)
- Build webhook receiver + router
- Implement SFDC + Gong API clients
- Set up channel-opp mapping database

**Week 3-5: Intelligence Layer**
- LLM prompt engineering for initial context blast
- Conversation analysis prompt (extract decisions/blockers)
- MEDDICC templates for all stages
- Next steps generation logic

**Week 6-7: Slack Integration**
- Channel creation + idempotency
- Member invitation automation
- Message posting with @here/@channel
- Message formatting (markdown, emojis, structure)

**Week 8-9: Conversation Continuity**
- Implement Slack message history fetching
- Build conversation analysis pipeline
- Test stage-to-stage context carryover

**Week 10-11: Testing + Pilot**
- Shadow mode: Create channels but don't notify (5 opps)
- Pilot: 3-5 reps with full notifications
- Fix bugs, refine prompts

**Week 12-14: Rollout**
- Expand to 10+ reps
- Sales team training session
- Collect feedback via surveys + 1:1s

## Phase 1 Deliverables

1. **Working bot** handling full opp lifecycle
2. **MEDDICC templates** for all 5 stages
3. **Conversation analysis engine** extracting decisions/blockers
4. **Metrics dashboard** (track channels created, engagement, accuracy)
5. **User feedback report** with quantitative + qualitative data
6. **Go/No-Go recommendation** for Phase 2

## Phase 1 Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| SFDC webhook failures | Manual trigger fallback (Slack command: `/closer-bot sync [opp-id]`) |
| Gong API rate limits | Cache transcripts, batch processing, exponential backoff |
| Poor conversation analysis | Confidence scoring, flag uncertain extractions for rep review |
| Channel notification fatigue | Allow per-rep notification preferences, test @channel vs @here |
| Duplicate channel creation | Idempotency checks via channel-opp mapping DB |
| Reps ignore channels | A/B test: DM + channel post vs channel-only |
| Data privacy concerns | Audit trail, no external LLM training, SOC2 compliance |
| Context carryover errors | Show "what changed" explicitly, allow rep to correct bot |

## Phase 1 Costs (Rough Estimate)

- Development time: 2 engineers × 14 weeks = 28 engineer-weeks
- LLM API costs: ~$300-500/month (more prompts for conversation analysis)
- Infrastructure: ~$100/month (database + compute)
- **Total:** ~$200K-250K (assuming $150K loaded engineer cost)

## Go/No-Go Decision Criteria

**GO to Phase 2 if:**
- ✅ 7+ out of 10 pilot reps actively use channels
- ✅ Context accuracy >80% (rep feedback)
- ✅ Managers report: "I have better visibility now"
- ✅ No P0/P1 bugs for 2 consecutive weeks
- ✅ Sales leadership endorses Phase 2 investment

**ITERATE on Phase 1 if:**
- 🔄 Engagement is moderate (50-65%)
- 🔄 Feedback: "Useful but needs better X" (specific fixable issues)
- 🔄 Technical stability issues but architecture is sound
- 🔄 MEDDICC templates need refinement

**PIVOT/STOP if:**
- ❌ <5 reps find it valuable after 4 weeks
- ❌ Reps say: "This creates more noise than signal"
- ❌ Fundamental data access blocker (can't get Gong transcripts, etc.)
- ❌ Sales leadership loses confidence
- ❌ Major security/privacy concerns uncovered
