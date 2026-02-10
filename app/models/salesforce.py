"""
Pydantic models for Salesforce webhook payloads
Supports all 455 Salesforce Opportunity fields (35 standard + 420 custom)
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field


class SalesforceOpportunity(BaseModel):
    """
    Complete Salesforce Opportunity model with all 455 fields
    Using Optional for all fields since webhook may contain partial data
    """

    # ===== STANDARD FIELDS (35) =====
    Id: Optional[str] = None
    IsDeleted: Optional[bool] = None
    AccountId: Optional[str] = None
    Name: Optional[str] = None
    Description: Optional[str] = None
    StageName: Optional[str] = None
    Amount: Optional[float] = None
    Probability: Optional[float] = None
    CloseDate: Optional[date] = None
    Type: Optional[str] = None
    NextStep: Optional[str] = None
    LeadSource: Optional[str] = None
    IsClosed: Optional[bool] = None
    IsWon: Optional[bool] = None
    ForecastCategory: Optional[str] = None
    ForecastCategoryName: Optional[str] = None
    CampaignId: Optional[str] = None
    HasOpportunityLineItem: Optional[bool] = None
    Pricebook2Id: Optional[str] = None
    OwnerId: Optional[str] = None
    CreatedDate: Optional[datetime] = None
    CreatedById: Optional[str] = None
    LastModifiedDate: Optional[datetime] = None
    LastModifiedById: Optional[str] = None
    SystemModstamp: Optional[datetime] = None
    LastActivityDate: Optional[date] = None
    LastStageChangeDate: Optional[datetime] = None
    ContactId: Optional[str] = None
    LastViewedDate: Optional[datetime] = None
    LastReferencedDate: Optional[datetime] = None
    SyncedQuoteId: Optional[str] = None
    HasOpenActivity: Optional[bool] = None
    HasOverdueTask: Optional[bool] = None
    LastAmountChangedHistoryId: Optional[str] = None
    LastCloseDateChangedHistoryId: Optional[str] = None

    # ===== CUSTOM FIELDS (420) =====
    # Basic Qualification Fields
    Budget__c: Optional[str] = None
    Authority__c: Optional[str] = None
    Customer_Pain__c: Optional[str] = None
    Impending_Event__c: Optional[str] = None
    Timeline__c: Optional[str] = None

    # Lead Source & Attribution
    Marketplace_Order_Number__c: Optional[str] = None
    Lead_Source_Detail__c: Optional[str] = None
    Lead_Source_Detail_Original__c: Optional[str] = None
    Lead_Source_Original__c: Optional[str] = None
    Primary_Campaign_Source_Parent__c: Optional[str] = None
    Primary_Campaign_Source_Campaign_Type__c: Optional[str] = None
    Primary_Campaign_Theme__c: Optional[str] = None
    GCLID__c: Optional[str] = None
    Marketing_Source_Type__c: Optional[str] = None
    Original_Source_Type__c: Optional[str] = None
    Source_Type__c: Optional[str] = None
    Most_Recent_Campaign_at_MQL__c: Optional[str] = None
    Tech_Alliance_Source_Type__c: Optional[str] = None

    # Competition
    Competitor__c: Optional[str] = None
    Competitive__c: Optional[bool] = None
    Competing_Against_Checkbox__c: Optional[bool] = None
    Competitor_Involved__c: Optional[str] = None
    Competitive_Loss_Vendor__c: Optional[str] = None
    First_Competing_Technology__c: Optional[str] = None
    POC_Second_Competing_Technology__c: Optional[str] = None

    # Individual competitor flags
    Blink_Ops__c: Optional[bool] = None
    D3_Security__c: Optional[bool] = None
    DEVO_SOAR__c: Optional[bool] = None
    FortiSOAR__c: Optional[bool] = None
    Google_Chronicle__c: Optional[bool] = None
    Hive__c: Optional[bool] = None
    Homegrown_Tool__c: Optional[bool] = None
    IBM_Resilient__c: Optional[bool] = None
    Microsoft__c: Optional[bool] = None
    No_Existing_Technology__c: Optional[bool] = None
    Okta__c: Optional[bool] = None
    PA_XSOAR__c: Optional[bool] = None
    Rapid7__c: Optional[bool] = None
    Service_Now__c: Optional[bool] = None
    Splunk_SOAR__c: Optional[bool] = None
    Swimlane__c: Optional[bool] = None
    Unknown__c: Optional[bool] = None
    Workato__c: Optional[bool] = None
    Zapier__c: Optional[bool] = None
    Sumo_Logic__c: Optional[bool] = None

    # Marketplace & Reseller
    Marketplace_Platform__c: Optional[str] = None
    Marketplace_Reseller_ID__c: Optional[str] = None
    Private_offer_ID__c: Optional[str] = None
    Cloud_Account_ID__c: Optional[str] = None
    Private_Offer_URL__c: Optional[str] = None
    MarketplaceContact__c: Optional[str] = None
    Marketplace__c: Optional[str] = None
    Marketplace_Co_Sell__c: Optional[bool] = None
    WIll_this_be_a_Marketplace_Transaction__c: Optional[str] = None

    # Reseller & Distribution
    Reseller__c: Optional[str] = None
    Distributor__c: Optional[str] = None
    One_Time_Reseller__c: Optional[str] = None
    MSSP__c: Optional[str] = None

    # Technology & Use Cases
    Technology_Stack__c: Optional[str] = None
    Other_Technology_Stack__c: Optional[str] = None
    Technology_Stack_Roll_Up__c: Optional[float] = None
    Use_Cases__c: Optional[str] = None
    Other_Use_Case__c: Optional[str] = None
    Replacing_Technology__c: Optional[str] = None
    Teams_Using_Torq__c: Optional[str] = None
    How_Did_You_Hear_About_Torq__c: Optional[str] = None

    # Partners
    TechnologyPartner__c: Optional[str] = None
    Partner_Partner_Type__c: Optional[str] = None
    Partner_AE__c: Optional[str] = None
    Partner_AE_Email__c: Optional[str] = None
    Partner_SA__c: Optional[str] = None
    Partner_Email__c: Optional[str] = None
    Partner_Role_Summary__c: Optional[str] = None

    # Deal Registration
    Deal_Reg_Date__c: Optional[date] = None
    Deal_Reg_Expiration_Date__c: Optional[date] = None
    Deal_Reg_Number__c: Optional[float] = None
    Deal_Reg_Status__c: Optional[str] = None
    Deal_Reg_Expires_Today__c: Optional[bool] = None
    Deal_Reg_Additional_Notification__c: Optional[str] = None
    Deal_Reg_Managed_Services__c: Optional[str] = None
    Deal_Reg_Approval_Date__c: Optional[date] = None
    Deal_Reg_Expiration_Warning_75_Days__c: Optional[date] = None
    Deal_Reg_Expiration_Warning_75_Days_True__c: Optional[bool] = None
    Deal_Reg_Expiration_Warning_Sent__c: Optional[bool] = None

    # Channel & Partnerships
    Channel_Manager_Notes__c: Optional[str] = None
    Channel_Type__c: Optional[str] = None
    Channel_Business_Manager__c: Optional[str] = None
    Global_Channel_Manager__c: Optional[str] = None

    # Financial Fields (ARR, Bookings, etc.)
    Amount_Won__c: Optional[float] = None
    ARR__c: Optional[float] = None
    ARR_currency__c: Optional[float] = None
    ARR_Tracked__c: Optional[float] = None
    Net_New_ARR__c: Optional[float] = None
    Net_New_ARR2__c: Optional[float] = None
    Open_Net_New_ARR__c: Optional[float] = None
    Closed_Won_Net_New_ARR__c: Optional[float] = None
    Net_New_ARR_Discrepancy__c: Optional[bool] = None
    Renewal_ARR__c: Optional[float] = None
    Renewal_ARR_Override__c: Optional[float] = None
    Max_Term_Months__c: Optional[float] = None
    Include_Won_Upgrade_in_ARR_Calculation__c: Optional[bool] = None

    # Subskribe Fields (Subscription Management)
    subskribe__Billing_Cycle__c: Optional[str] = None
    subskribe__Payment_Term__c: Optional[str] = None
    subskribe__Non_Recurring_Total__c: Optional[float] = None
    subskribe__Recurring_Total__c: Optional[float] = None
    subskribe__Order_Average_ARR__c: Optional[float] = None
    subskribe__Order_Delta_ARR__c: Optional[float] = None
    subskribe__Order_Entry_ARR__c: Optional[float] = None
    subskribe__Order_Exit_ARR__c: Optional[float] = None
    subskribe__Subscription_ARR__c: Optional[float] = None
    subskribe__Subscription_Average_ARR__c: Optional[float] = None
    subskribe__Subscription_Entry_ARR__c: Optional[float] = None
    subskribe__Subscription_TCV__c: Optional[float] = None
    subskribe__Subscription_Exit_ARR__c: Optional[float] = None
    subskribe__Subskribe_ARR_Exit__c: Optional[float] = None
    subskribe__Subskribe_Auto_Renewal__c: Optional[bool] = None
    subskribe__Subskribe_Existing_Subscription_ID__c: Optional[str] = None
    subskribe__Subskribe_ExitARR__c: Optional[float] = None
    subskribe__Subskribe_Expected_ARR__c: Optional[float] = None
    subskribe__Subskribe_Opportunity_Link__c: Optional[str] = None
    subskribe__Subskribe_OrderTotal__c: Optional[float] = None
    subskribe__Subskribe_Order_Execution_Date__c: Optional[date] = None
    subskribe__Subskribe_Order_Link__c: Optional[str] = None
    subskribe__Subskribe_Order_Status__c: Optional[str] = None
    subskribe__Subskribe_Order_Total__c: Optional[float] = None
    subskribe__Subskribe_Order_Type__c: Optional[str] = None
    subskribe__Subskribe_Primary_Order_ID__c: Optional[str] = None
    subskribe__Subskribe_Subscription_Link__c: Optional[str] = None
    subskribe__Subskribe_Term_End_Date__c: Optional[date] = None
    subskribe__Subskribe_Term_Start_Date__c: Optional[date] = None
    subskribe__Subskribe_Order_Discount_Percent__c: Optional[float] = None
    subskribe__Subskribe_Order_Discount_Total__c: Optional[float] = None
    subskribe__Subskribe_Order_Expiration_Date__c: Optional[date] = None
    subskribe__Subskribe_Order_Start_Date_Type__c: Optional[str] = None
    subskribe__Subskribe_Composite_Order_Delta_ARR__c: Optional[float] = None
    subskribe__Subskribe_Composite_Order_Link__c: Optional[str] = None
    subskribe__Subskribe_Composite_Order_Total__c: Optional[float] = None
    subskribe__Subskribe_Primary_Composite_Order_ID__c: Optional[str] = None

    # Subscription & Account
    Subscription__c: Optional[str] = None
    Subskribe_Subscription_ID__c: Optional[str] = None
    Account_Renewal_Uplift__c: Optional[float] = None
    Account_Payment_Terms__c: Optional[str] = None
    Account_Billing_Cycle__c: Optional[str] = None
    Account_Auto_Renewal__c: Optional[bool] = None
    Account_Renewal_Notice__c: Optional[str] = None
    Account_ARR_Now_at_Close__c: Optional[float] = None

    # SPIFF Fields (Sales Incentives)
    SPIFF_Account_ARR_Now__c: Optional[float] = None
    SPIFF_Total_ARR_For_SPIFF__c: Optional[float] = None
    SPIFF_Renewal_Baseline__c: Optional[float] = None
    SPIFF_ARR_Baseline_at_Close__c: Optional[float] = None
    SPIFF_ARR_Baseline_Stamped_On__c: Optional[date] = None
    SPIFF_ARR_Baseline_Status__c: Optional[str] = None
    Spiff_Next_Baseline__c: Optional[float] = None
    Spiff_Annual_Baseline_at_Close__c: Optional[float] = None

    # Stage Dates
    Business_Validation_Date__c: Optional[date] = None
    Closed_Lost_Date__c: Optional[date] = None
    Closed_Pending_Date__c: Optional[date] = None
    Closed_Won_Date__c: Optional[date] = None
    Contracting_Date__c: Optional[date] = None
    Pre_Qualification_Date__c: Optional[date] = None
    Qualification_Date__c: Optional[date] = None
    Solution_Definition_Date__c: Optional[date] = None
    Technical_Validation_Date__c: Optional[date] = None

    # Stage Flags
    Business_Validation__c: Optional[bool] = None
    Closed_Pending__c: Optional[bool] = None
    Closed_Won__c: Optional[bool] = None
    Contracting__c: Optional[bool] = None
    Pre_Qualification__c: Optional[bool] = None
    Qualification__c: Optional[bool] = None
    Solution_Definition__c: Optional[bool] = None
    Technical_Validation__c: Optional[bool] = None

    # Stage Velocity
    Bus_Val_Contracting__c: Optional[float] = None
    Contract_Close_Pending__c: Optional[float] = None
    Pending_Won__c: Optional[float] = None
    Pre_Qual_Qual__c: Optional[float] = None
    Qual_Solution_Def__c: Optional[float] = None
    SD_TV__c: Optional[float] = None
    Tech_Val_Bus_Val__c: Optional[float] = None

    # POC (Proof of Concept) Fields
    POC_Customer_Lead__c: Optional[str] = None
    POC_Customer_Lead_Title__c: Optional[str] = None
    POC_Technical_Champion__c: Optional[str] = None
    POC_Customer_Plan__c: Optional[str] = None
    POC_Customer_has_Tenant_Access__c: Optional[bool] = None
    POC_Target_End_Date__c: Optional[date] = None
    POC_Actual_End_Date__c: Optional[date] = None
    POC_Risk_Level__c: Optional[str] = None
    POC_Risk_Mitigation__c: Optional[str] = None
    POC_Scope__c: Optional[str] = None
    POC_Self_Evaluation__c: Optional[bool] = None
    POC_Start_Date__c: Optional[date] = None
    POC_Kickoff_Call_Date__c: Optional[date] = None
    POC_Status__c: Optional[str] = None
    POC_Summary__c: Optional[str] = None
    POC_Tenant__c: Optional[str] = None
    POC_TenantID__c: Optional[str] = None
    POC_Includes_Case_Management__c: Optional[bool] = None
    POC_Status_Last_Change_Date__c: Optional[date] = None
    POC_Won__c: Optional[bool] = None
    POC_Manager_Notes__c: Optional[str] = None
    POC_Hosting__c: Optional[str] = None
    POC_Usuage__c: Optional[str] = None
    POC_Prospect_Usage_Link__c: Optional[str] = None
    POC_Looker_Details__c: Optional[str] = None
    POC_Next_Steps__c: Optional[str] = None
    POC_Count__c: Optional[bool] = None
    POC_AI_Summary__c: Optional[str] = None
    POC_AI_Next_Steps__c: Optional[str] = None
    POC_MSSP_Replacing__c: Optional[str] = None
    POC_Workspace__c: Optional[str] = None
    POC_Placement__c: Optional[str] = None
    POC_Customer_Cloud_Provider__c: Optional[str] = None
    POC_Cycle_Start_Date__c: Optional[datetime] = None

    # Customer Success Fields
    CS_Risk_Mitigation__c: Optional[str] = None
    CS_Risk_Reason__c: Optional[str] = None
    CS_Sentiment__c: Optional[str] = None
    CS_Sentiment1__c: Optional[str] = None
    CS_Manager__c: Optional[str] = None
    CS_Next_Steps__c: Optional[str] = None
    Customer_Success_Manager__c: Optional[str] = None
    Customer_Lifecycle_Stage__c: Optional[str] = None
    Customer_Sentiment__c: Optional[str] = None

    # Expansion & Renewal
    Expansion_Details__c: Optional[str] = None
    Expansion_Sentiment__c: Optional[str] = None
    Meeting_Cadence__c: Optional[str] = None
    Risk_Reason__c: Optional[str] = None
    Technical_Sentiment__c: Optional[str] = None
    Workflow_Building__c: Optional[str] = None

    # MEDDICC Qualification Framework
    Champion__c: Optional[str] = None
    Champion_Title__c: Optional[str] = None
    Champion_Next_Steps__c: Optional[str] = None
    Champion_Score__c: Optional[float] = None
    Champion_Summary__c: Optional[str] = None
    Have_you_tested_your_Champion__c: Optional[str] = None
    Personal_Win_for_Champion__c: Optional[str] = None

    Economic_Buyer__c: Optional[str] = None
    Economic_Buyer_Title__c: Optional[str] = None
    Economic_Buyer_Next_Steps__c: Optional[str] = None
    Economic_Buyer_Score__c: Optional[float] = None
    Economic_Buyer_Summary__c: Optional[str] = None
    Is_Economic_Buyer_Aligned__c: Optional[str] = None

    Tech_Champion__c: Optional[str] = None
    Tech_Champion_Title__c: Optional[str] = None

    Procurement_Contact__c: Optional[str] = None

    Decision_Criteria_Next_Steps__c: Optional[str] = None
    Decision_Criteria_Summary__c: Optional[str] = None
    Decision_Criteria__c: Optional[float] = None
    Decision_Criteria_Scorecard__c: Optional[str] = None

    Decision_Process_Next_Steps__c: Optional[str] = None
    Decision_Process_Score__c: Optional[float] = None
    Decision_Process_Summary__c: Optional[str] = None
    Decision_Process__c: Optional[str] = None

    Competition_Score_Summary__c: Optional[str] = None
    Competition_Score__c: Optional[float] = None

    Implicate_Pain_Score__c: Optional[float] = None
    Implicate_Pain_Summary__c: Optional[str] = None
    Describe_Pain__c: Optional[str] = None
    Identified_Pain__c: Optional[str] = None

    Metrics_Score__c: Optional[float] = None
    Metrics_Scoring_Summary__c: Optional[str] = None
    Metrics_Defined__c: Optional[str] = None
    Describe_Identified_Metrics__c: Optional[str] = None

    Paper_Process_Next_Steps__c: Optional[str] = None
    Paper_Process_Score__c: Optional[float] = None
    Paper_Process_Summary__c: Optional[str] = None
    Paper_Process__c: Optional[str] = None
    Where_are_we_at_with_MSA_Negotiations__c: Optional[str] = None

    MEDDICC_Score__c: Optional[float] = None

    # Compelling Event
    Is_there_a_Compelling_Event__c: Optional[str] = None
    What_is_the_Compelling_Event__c: Optional[str] = None
    Timing_of_Compelling_Event__c: Optional[str] = None

    # Budget
    Has_Budget_been_Confirmed__c: Optional[str] = None

    # Engagement
    Who_from_Torq_have_they_met_with__c: Optional[str] = None

    # Scorecard
    OpportunityScorecard_Score__c: Optional[float] = None
    Scorecard_Completion__c: Optional[float] = None
    Playbook_Completion__c: Optional[float] = None

    # Product & Support
    Support_Package__c: Optional[str] = None
    Support_Type__c: Optional[str] = None
    Product_Type__c: Optional[str] = None
    Count_of_Products__c: Optional[float] = None
    Count_of_Quotes__c: Optional[float] = None
    Quote_in_Review__c: Optional[float] = None

    # Team & Owners
    Technical_Owner__c: Optional[str] = None
    Overlay_Architect__c: Optional[str] = None
    Project_Manager_Assigned__c: Optional[str] = None
    Lead_Worked_By__c: Optional[str] = None
    Sourced_By__c: Optional[str] = None
    Original_Opportunity_Owner__c: Optional[str] = None
    Owner_Active__c: Optional[bool] = None

    # Onboarding
    Onboarding_Weeks__c: Optional[float] = None
    Kickoff_Call_Date__c: Optional[date] = None
    Operational_Date__c: Optional[date] = None

    # Metrics & Analytics
    Opportunity_Count__c: Optional[float] = None
    Days_to_Close__c: Optional[float] = None
    Age__c: Optional[float] = None

    # Loss Analysis
    Loss_Reason__c: Optional[str] = None
    Loss_Details__c: Optional[str] = None
    Why_did_we_lose__c: Optional[str] = None
    What_didn_t_they_like__c: Optional[str] = None

    # Win Analysis
    Why_did_we_win__c: Optional[str] = None
    What_did_they_like__c: Optional[str] = None

    # RFP/RFI
    Is_there_an_RFI_RFP__c: Optional[str] = None
    RFP_RFI_Doc__c: Optional[str] = None
    Were_we_down_selected__c: Optional[str] = None

    # Strategic
    Strategic_Customer__c: Optional[bool] = None
    Barter_Deal__c: Optional[bool] = None
    Date_Proposed__c: Optional[date] = None

    # Escalations
    Escalation__c: Optional[bool] = None
    Description_of_Escalation__c: Optional[str] = None
    Escalation_Jira_Ticket__c: Optional[str] = None
    Escalation_Status__c: Optional[str] = None
    Escalation_Slack_Thread__c: Optional[str] = None
    Escalation_SE_SA__c: Optional[bool] = None

    Bug_Escalation__c: Optional[bool] = None
    Bug_Escalation_Description__c: Optional[str] = None
    Bug_Escalation_Link__c: Optional[str] = None
    Bug_Escalation_status__c: Optional[str] = None
    Bug_Escalation_Slack_Thread__c: Optional[str] = None

    Content_Escalation__c: Optional[bool] = None
    Content_Escalation_Description__c: Optional[str] = None
    Content_Escalation_Link__c: Optional[str] = None
    Content_Escalation_Status__c: Optional[str] = None
    Content_Escalation_Slack_Thread__c: Optional[str] = None

    RFE__c: Optional[bool] = None
    RFE_Escalation__c: Optional[str] = None
    RFE_Escalation_Description__c: Optional[str] = None
    RFE_Escalation_status__c: Optional[str] = None
    RFE_Escalation_Slack_Thread__c: Optional[str] = None

    RoadmapRequest__c: Optional[bool] = None
    RoadmapRequest1__c: Optional[str] = None
    Roadmap_Escalation_Description__c: Optional[str] = None
    Roadmap_Status__c: Optional[str] = None
    Roadmap_Date__c: Optional[date] = None
    AssignedTo__c: Optional[str] = None

    # Planning & Next Steps
    Close_Plan__c: Optional[str] = None
    Org_Chart__c: Optional[str] = None
    Potential_Blockers__c: Optional[str] = None
    Potential_Leverage_Points__c: Optional[str] = None
    Why_Torq__c: Optional[str] = None
    Why_Now__c: Optional[str] = None
    Next_Step_History_1__c: Optional[str] = None
    Next_Step_Last_Updated__c: Optional[datetime] = None
    Last_Session_Summary__c: Optional[str] = None
    Manager_Notes__c: Optional[str] = None
    Full_Story_Details__c: Optional[str] = None

    # Jira Integration
    Jira_POC_Link__c: Optional[str] = None

    # Gong Integration
    Gong__Gong_Count__c: Optional[float] = None
    Gong__MainCompetitors__c: Optional[str] = None

    # SalesLoft Integration
    SalesLoft1__Most_Recent_Cadence_Name__c: Optional[str] = None
    SalesLoft1__Most_Recent_Last_Completed_Step__c: Optional[float] = None
    SalesLoft1__Primary_Contact__c: Optional[str] = None

    # Outreach Integration
    Outreach_Attributed_Finished_Sequences__c: Optional[str] = None
    Outreach_Last_Touch_Contact__c: Optional[str] = None
    Outreach_Last_Touch_Sequence__c: Optional[str] = None
    Outreach_Sequence_Attributed__c: Optional[str] = None

    # People.ai Integration
    peopleai__EngagementLevel__c: Optional[float] = None
    peopleai__FirstTouch__c: Optional[datetime] = None
    peopleai__LastEmailReceivedDate__c: Optional[datetime] = None
    peopleai__LastEmailReceivedFrom__c: Optional[str] = None
    peopleai__LastEmailSentDate__c: Optional[datetime] = None
    peopleai__LastEmailSentFrom__c: Optional[str] = None
    peopleai__LastMeetingDate__c: Optional[datetime] = None
    peopleai__LastTouched__c: Optional[datetime] = None
    peopleai__NextMeetingDate__c: Optional[datetime] = None
    peopleai__TimeSpent__c: Optional[float] = None
    peopleai__TotalTimeSpent__c: Optional[str] = None

    # RollWorks Integration
    adroll__RollWorks_Influenced__c: Optional[bool] = None
    adroll__RollWorks_Influenced_Opportunity__c: Optional[bool] = None

    # LinkedIn Integration
    LID__LinkedIn_Company_Id__c: Optional[str] = None

    # ClosePlan Integration
    TSPC__CPDeal__c: Optional[str] = None
    TSPC__CPLastOppUpdateDate__c: Optional[datetime] = None
    TSPC__CPHasDeal__c: Optional[float] = None
    TSPC__CPIsLocalDeal__c: Optional[bool] = None
    TSPC__CPStaging__c: Optional[str] = None

    # Slack Integration
    Slack_Channel__c: Optional[str] = None

    # Validation & Admin
    ValidationBypassDateTime__c: Optional[datetime] = None
    IsValidationRuleBypassed__c: Optional[bool] = None
    Created_from_Lead__c: Optional[bool] = None

    # Segmentation
    Segment__c: Optional[str] = None
    Qualification_Type__c: Optional[str] = None
    Transaction_Type__c: Optional[str] = None

    # Filters & Helper Fields
    Filter_del__c: Optional[date] = None
    OpportunityID_18__c: Optional[str] = None
    OpportuntyName__c: Optional[str] = None
    Opp_Owner_Territory_Date_Translation__c: Optional[date] = None

    # Cloning
    CloneID__c: Optional[str] = None
    ID_to_be_Cloned__c: Optional[str] = None

    # Pre-Qualification
    Pre_Qual_Meeting_Complete__c: Optional[bool] = None
    Pre_Qual_Meeting_Date__c: Optional[date] = None

    # New Business
    New_Business_Meeting_Count__c: Optional[float] = None

    # License
    License_End_Date__c: Optional[date] = None

    # SOAR
    SOAR_Renewal_Date__c: Optional[date] = None

    # Socrates
    Socrates__c: Optional[bool] = None

    # ROI
    ROI_Source__c: Optional[str] = None

    # Campaign Influence
    Processed_for_Campaign_Influence__c: Optional[bool] = None

    # Holdover
    Holdover_Approval_Date__c: Optional[date] = None

    # Assignment
    Missing_State_Flag_c__c: Optional[bool] = None
    Assignment_Source_c__c: Optional[str] = None
    CBM_Assignment_Override__c: Optional[bool] = None
    CBM_Auto_Assignment__c: Optional[bool] = None
    CBM_Auto_Assigned_Date__c: Optional[datetime] = None

    # Temp/Sandbox
    Temp_ARR_Simulation_Sandbox_Only__c: Optional[float] = None

    # Split Deals
    X50_50_Split__c: Optional[str] = None

    # Special Terms
    order_form_special_terms__c: Optional[str] = None
    Invoice_Bill_To_Email__c: Optional[str] = None

    # Push Tracking
    Push_Count__c: Optional[float] = None
    Push_Reason__c: Optional[str] = None
    Push_Details__c: Optional[str] = None
    Last_Push_Date__c: Optional[date] = None
    Push_Reason_History__c: Optional[str] = None

    # Fiscal Period
    Fiscal_Quarter__c: Optional[float] = None
    Fiscal_Year__c: Optional[float] = None

    # Product Features (Hyperautomation & HyperSOC)
    Hyperautomation_Automation_Building__c: Optional[str] = None
    Hyperautomation_Monitoring_Observabi__c: Optional[str] = None
    Hyperautomation_Enterprise_Grade__c: Optional[str] = None
    Hyperautomation_Content__c: Optional[str] = None
    HyperSOC_Dashboard_Reporting_c__c: Optional[str] = None
    HyperSOC_Case_Management__c: Optional[str] = None
    HyperSOC_Threat_Intel__c: Optional[str] = None
    HyperSOC_Socrates__c: Optional[str] = None
    Cross_pillars_Interact__c: Optional[str] = None

    # AI Agent
    AI_Agent_BYO__c: Optional[str] = None

    class Config:
        # Allow extra fields that might come in webhook but aren't in our schema
        extra = "allow"


class SalesforceWebhookPayload(BaseModel):
    """
    Salesforce webhook payload structure
    """
    event_type: str = Field(..., description="Type of event: 'opportunity_created', 'stage_changed', etc.")
    opportunity: SalesforceOpportunity = Field(..., description="Opportunity data")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional webhook metadata")

    class Config:
        extra = "allow"
