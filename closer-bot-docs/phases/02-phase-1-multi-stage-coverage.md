# Phase 1: Multi-Stage Coverage

**Prerequisites:** MVP proven successful with Qualification stage

## Phase Goals

Expand the bot to support ALL MEDDIC stages with stage-specific playbooks and context.

## Scope: All Sales Stages

### Stage Coverage

| Stage | Bot Actions | Exit Criteria Check |
|-------|-------------|---------------------|
| **Qualification** | Already done in MVP | EB identified in Gong |
| **Solution Definition** | NEW: Decision Criteria playbook | Tech fit confirmed in Slack |
| **Technical Validation** | NEW: Decision Process mapping | POC/demo completed |
| **Business Validation** | NEW: Pain + Impact quantification | Mutual Action Plan shared |
| **Contracting** | NEW: Paper Process guide | Legal contact in SFDC |

### New Functionality Per Stage

**Solution Definition Entry:**
- Context Blast includes:
  - Technical requirements mentioned in Gong calls
  - Competitor mentions (flag for Klue integration in Phase 2)
  - Decision Criteria template
  - Recommended demo scenarios based on account industry

**Technical Validation Entry:**
- Context Blast includes:
  - POC success criteria template
  - Technical stakeholder engagement history
  - Product usage data (if applicable)
  - Decision Process discovery questions

**Business Validation Entry:**
- Context Blast includes:
  - ROI calculator template
  - Economic Buyer engagement summary
  - Pain points identified so far (from Gong)
  - MAP (Mutual Action Plan) template

**Contracting Entry:**
- Context Blast includes:
  - Legal/procurement contact checklist
  - Common redlines from similar deals
  - Closing timeline expectations
  - Paper Process questions

## Technical Enhancements

### 1. Stage-Specific Templates Engine

```python
# Pseudocode structure
class MEDDICPlaybookEngine:
    def get_playbook(self, stage: str) -> Playbook:
        return {
            "qualification": QualificationPlaybook(),
            "solution_definition": SolutionDefinitionPlaybook(),
            "technical_validation": TechnicalValidationPlaybook(),
            "business_validation": BusinessValidationPlaybook(),
            "contracting": ContractingPlaybook()
        }[stage]

    def generate_context_blast(self, opp: Opportunity) -> Message:
        playbook = self.get_playbook(opp.stage)
        return playbook.build_context(opp)
```

### 2. Gong Intelligence Extraction (Basic)

Extract mentions of:
- Decision criteria keywords
- Competitor names
- Pain point phrases
- Economic buyer job titles
- Timeline commitments

**Method:** Keyword matching + simple NLP (not full MEDDIC extraction yet)

### 3. Channel Management

- Persist channels across stage transitions
- Update channel topic to reflect current stage
- Archive channels when deal closes (won/lost)

## Phase 1 Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Stage Coverage | 100% of stages supported | All 5 stages have playbooks |
| Rep Adoption | 70% of reps use it | % of eligible opps with channels |
| Context Accuracy | 85% relevance score | Rep feedback surveys |
| Time Saved | 30 min/opp avg | Rep self-reporting |

## Timeline: 8-10 Weeks

**Weeks 1-2:** Design stage-specific playbooks with Sales team
**Weeks 3-5:** Implement template engine + Gong keyword extraction
**Weeks 6-7:** Testing with pilot team (expand to 10 reps)
**Weeks 8-10:** Rollout to full sales team + training

## Deliverables

1. ✅ 5 complete MEDDIC playbooks (one per stage)
2. ✅ Updated bot supporting all stages
3. ✅ Training deck for sales team
4. ✅ Metrics dashboard v2 (track per-stage usage)
5. ✅ Documented lessons learned

## Dependencies

- Sales team collaboration for playbook content (10-15 hours total)
- Gong API access with transcript retrieval
- SFDC field mapping confirmed for all stages

## Risks & Mitigation

| Risk | Mitigation |
|------|-----------|
| Playbook content disagreement | Sales leadership final approver |
| Gong keyword extraction too noisy | Human-in-loop flagging for refinement |
| Rep overwhelm from too many channels | Channel consolidation (one per opp) |
| Different teams use different stage names | Configurable stage mapping |

## Exit Criteria for Phase 1

**Ready for Phase 2 when:**
- ✅ All 5 stages supported and stable
- ✅ 70%+ rep adoption
- ✅ Positive feedback from managers on visibility
- ✅ No P0/P1 bugs for 2 consecutive weeks
