# Sales Stage Guide Integration

## Overview

The AI Sales Copilot now uses the **Full Torq Sales Cycle** guide to provide stage-specific deal health assessments. When an opportunity updates in Salesforce, the AI automatically:

1. ✅ Identifies the current sales stage
2. ✅ Loads the relevant stage requirements (entry/exit conditions, required fields, red flags)
3. ✅ Analyzes the opportunity against these requirements
4. ✅ Flags missing data and red flags in the Slack message
5. ✅ Recommends specific next-step actions

## How It Works

### 1. Sales Guide Structure

The sales guide is stored in markdown at:
```
docs/professional_reference/sales_guide.md
```

It contains:
- **Stage Mapping**: Maps Salesforce stage names to guide sections
- **7 Stage Sections**: Each with Entry/Exit Conditions, Required Fields, Red Flags, and Next Steps

### 2. Stage Mapping

The guide includes a mapping section that connects your Salesforce stages to the guide:

```markdown
## Salesforce Stage Mapping

- **Prospecting, Lead** → Stage 1: Pre-Qualification
- **Qualification, Discovery** → Stage 2: Qualification
- **Needs Analysis, Solution Fit** → Stage 3: Solution Definition
- **POC, Technical Validation** → Stage 4: Technical Validation
- **Executive Review, Business Validation** → Stage 5: Business Validation
- **Negotiation, Contract Review, Contracting** → Stage 6: Contracting
- **Closed Won, Pending Implementation** → Stage 7: Closed Pending / Won
```

**To customize:** Edit this section to match your actual Salesforce stage names.

### 3. Stage Extraction

The `SalesStageExtractor` service:
- Parses the sales guide markdown
- Maps Salesforce stage names to guide sections
- Extracts the full section text including all subsections

**Location:** `services/sales_stage_extractor.py`

### 4. Gemini Integration

When generating Slack messages, the `GeminiService`:
- Gets the current opportunity stage
- Loads the stage-specific guide section
- Includes it in the AI system instruction
- AI analyzes the opportunity against stage requirements

**Updated method:** `services/gemini.py::generate_update()`

## Example AI Analysis

With the stage guide, the AI now provides assessments like:

```
🤖 AI Analysis

*Stage Assessment: Qualification*

*Missing Critical Data:*
- ❌ Champion identified (Name and influence level)
- ❌ Detailed pain & impact (Metrics/areas affected)
- ❌ Decision roles (Who is involved)

*Red Flags Detected:*
⚠️ Timeline unclear/too long
⚠️ No measurable impact or metrics documented

*Deal Health:* At Risk - Missing key qualification criteria

*Recommended Next Steps:*
1. Run discovery call to uncover metrics and quantify pain
2. Identify and document champion with influence level
3. Map decision-making roles and process
4. Set clear preliminary timeline for evaluation
```

## Testing

### Test Stage Extraction
```bash
python3 scripts/test_stage_extractor.py
```

Verifies:
- Stage mapping loads correctly
- All stages can be extracted
- Section content includes all subsections

### Test Integration
```bash
python3 scripts/test_stage_guide_loading.py
```

Verifies:
- Guide loading works for all stages
- All required subsections present
- Ready for Gemini integration

### Test End-to-End (requires API key)
```bash
python3 scripts/test_stage_guide_integration.py
```

Verifies:
- Gemini receives stage guide
- AI analysis includes stage-specific insights

## Customization

### Update Stage Requirements

Edit `docs/professional_reference/sales_guide.md` to:
- Change entry/exit conditions
- Add/remove required fields
- Update red flags
- Modify next-step recommendations

Changes take effect immediately - no code deployment needed.

### Update Stage Mapping

If your Salesforce stage names change:
1. Edit the "Salesforce Stage Mapping" section in the guide
2. Add new mappings in the format: `**SF Stage Name** → Stage X: Guide Name`
3. Changes take effect on next opportunity update

### Add New Stages

1. Add the mapping to "Salesforce Stage Mapping"
2. Add a new `## Stage X: Name` section with all subsections
3. The extractor will automatically pick it up

## Architecture

```
Salesforce Webhook
    ↓
WebhookOrchestrator
    ↓
UpdateMessageBuilder
    ↓
GeminiService.generate_update()
    ├── SalesStageExtractor.get_stage_guide(stage)
    │   ├── Load sales_guide.md
    │   ├── Parse stage mapping
    │   └── Extract stage section
    ↓
Gemini AI (with stage guide in system instruction)
    ↓
Intelligent Slack Message
    ├── Stage-specific assessment
    ├── Missing required fields
    ├── Red flags detected
    └── Recommended next steps
```

## Benefits

1. **Context-Aware**: AI knows exactly what's required for each stage
2. **Proactive**: Flags missing data before it blocks deal progression
3. **Actionable**: Recommends specific next steps based on stage
4. **Maintainable**: Sales team can update guide without code changes
5. **Consistent**: All reps get same standards and best practices

## Next Steps

To enhance this system:
- [ ] Add custom field mapping (map Salesforce fields to guide requirements)
- [ ] Track stage duration and flag long delays
- [ ] Compare deals at same stage (benchmark analysis)
- [ ] Suggest optimal stage transitions based on completed criteria
- [ ] Generate stage-specific checklists in Slack

---

Last updated: 2026-02-10
