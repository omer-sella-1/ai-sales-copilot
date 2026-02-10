================================================================================
STANDARD FIELDS (35)
================================================================================
  Id                                       id              Opportunity ID
  IsDeleted                                boolean         Deleted
  AccountId                                reference       Account ID
  Name                                     string          Name
  Description                              textarea        Description
  StageName                                picklist        Stage
  Amount                                   currency        Bookings
  Probability                              percent         Probability (%)
  CloseDate                                date            Close Date
  Type                                     picklist        Opportunity Type
  NextStep                                 string          Next Step
  LeadSource                               picklist        Lead Source
  IsClosed                                 boolean         Closed
  IsWon                                    boolean         Won
  ForecastCategory                         picklist        Forecast Category
  ForecastCategoryName                     picklist        Forecast Category
  CampaignId                               reference       Campaign ID
  HasOpportunityLineItem                   boolean         Has Line Item
  Pricebook2Id                             reference       Price Book ID
  OwnerId                                  reference       Owner ID
  CreatedDate                              datetime        Created Date
  CreatedById                              reference       Created By ID
  LastModifiedDate                         datetime        Last Modified Date
  LastModifiedById                         reference       Last Modified By ID
  SystemModstamp                           datetime        System Modstamp
  LastActivityDate                         date            Last Activity
  LastStageChangeDate                      datetime        Last Stage Change Date
  ContactId                                reference       Contact ID
  LastViewedDate                           datetime        Last Viewed Date
  LastReferencedDate                       datetime        Last Referenced Date
  SyncedQuoteId                            reference       Quote ID
  HasOpenActivity                          boolean         Has Open Activity
  HasOverdueTask                           boolean         Has Overdue Task
  LastAmountChangedHistoryId               reference       Opportunity History ID
  LastCloseDateChangedHistoryId            reference       Opportunity History ID

================================================================================
CUSTOM FIELDS (420)
================================================================================
  Budget__c                                string          Budget
  Authority__c                             string          Authority
  Customer_Pain__c                         string          Why do anything?
  Impending_Event__c                       string          Impending Event
  Marketplace_Order_Number__c              string          Marketplace Order Number
  Lead_Source_Detail__c                    string          Lead Source Detail
  Lead_Source_Detail_Original__c           string          Lead Source Detail (Original)
  Lead_Source_Original__c                  picklist        Lead Source Original
  Competitor__c                            multipicklist   Competing Against
  Timeline__c                              string          Timeline
  Primary_Campaign_Source_Parent__c        string          Primary Campaign Source: Parent
  GCLID__c                                 string          GCLID
  ValidationBypassDateTime__c              datetime        ValidationBypassDateTime
  IsValidationRuleBypassed__c              boolean         IsValidationRuleBypassed
  Age__c                                   double          Age
  OpportunityScorecard_Score__c            double          Scorecard Score
  Scorecard_Completion__c                  percent         Scorecard Completion %
  Marketplace_Platform__c                  picklist        Marketplace Platform
  Loss_Details__c                          textarea        Loss Details
  Reseller__c                              reference       Reseller
  Technology_Stack__c                      multipicklist   Technology Stack
  SalesLoft1__Most_Recent_Cadence_Name__c  string          Most Recent Cadence - Cadence Name
  SalesLoft1__Most_Recent_Last_Completed_Step__c double          Most Recent Cadence - Last Step Number
  SalesLoft1__Primary_Contact__c           reference       SalesLoft Primary Contact
  Use_Cases__c                             multipicklist   Use Cases
  Marketplace_Reseller_ID__c               textarea        Marketplace Reseller ID
  Private_offer_ID__c                      string          Private Offer ID
  OpportunityID_18__c                      string          OpportunityID (18)
  Other_Technology_Stack__c                string          Other Technology Stack
  Other_Use_Case__c                        string          Other Use Case
  TechnologyPartner__c                     reference       Technology Partner
  Gong__Gong_Count__c                      double          Gong Count
  Gong__MainCompetitors__c                 string          Main Competitor(s)
  Opp_Owner_Territory_Date_Translation__c  date            Opp Owner Territory Date Translation
  subskribe__Subskribe_Order_Discount_Percent__c percent         Subskribe Order Discount (%)
  Support_Package__c                       textarea        Support Package
  Support_Type__c                          string          Support Type
  Technical_Owner__c                       reference       Technical Owner
  Onboarding_Weeks__c                      double          Onboarding Weeks
  Lead_Worked_By__c                        reference       Lead Worked By
  Project_Manager_Assigned__c              reference       Product Manager Assigned
  Partner_Partner_Type__c                  string          Partner: Partner Type
  Amount_Won__c                            currency        Amount Won
  Opportunity_Count__c                     double          Opportunity Count
  Days_to_Close__c                         double          Opp to Close Velocity
  Loss_Reason__c                           picklist        Loss Reason
  Distributor__c                           reference       Distributor
  Marketplace__c                           reference       Marketplace
  Jira_POC_Link__c                         url             Jira POC Link
  Next_Step_History_1__c                   textarea        Next Step History
  Partner_AE__c                            reference       Partner AE
  Partner_AE_Email__c                      string          Partner AE Email
  Quote_in_Review__c                       double          Quote in Review
  LID__LinkedIn_Company_Id__c              string          LinkedIn Company Id
  Customer_Success_Manager__c              reference       Customer Success Manager
  MarketplaceContact__c                    reference       Marketplace Contact
  Cloud_Account_ID__c                      string          Marketplace Customer ID
  Private_Offer_URL__c                     url             Private Offer URL
  Champion__c                              reference       Champion
  Economic_Buyer__c                        reference       Economic Buyer
  Tech_Champion__c                         reference       Tech Champion
  Count_of_Products__c                     double          Count of Products
  Count_of_Quotes__c                       double          Count of Quotes
  Primary_Campaign_Source_Campaign_Type__c string          Primary Campaign Source: Campaign Type
  MSSP__c                                  reference       MSSP
  Invoice_Bill_To_Email__c                 email           Invoice Bill To Email
  Closed_Won_Net_New_ARR__c                currency        Closed Won Net New ARR
  Max_Term_Months__c                       double          Max Term (Months)
  Include_Won_Upgrade_in_ARR_Calculation__c boolean         Include Won Upgrade in ARR Calculation
  Net_New_ARR__c                           currency        Net New ARR
  Open_Net_New_ARR__c                      currency        Open Net New ARR
  Renewal_ARR__c                           currency        Renewal ARR
  ARR__c                                   currency        ARR (Roll-Up Summary)
  adroll__RollWorks_Influenced__c          boolean         RollWorks Influenced (Deprecated)
  adroll__RollWorks_Influenced_Opportunity__c boolean         RollWorks Influenced (Deprecated)
  Channel_Manager_Notes__c                 textarea        Channel Manager Notes
  Deal_Reg_Date__c                         date            Deal Reg Date
  Deal_Reg_Expiration_Date__c              date            Deal Reg Expiration Date
  Deal_Reg_Number__c                       double          Deal Reg #
  Deal_Reg_Status__c                       picklist        Deal Reg Status
  Partner_SA__c                            reference       Partner SA
  Deal_Reg_Expires_Today__c                boolean         Deal Reg Expires Today
  Primary_Campaign_Theme__c                string          Primary Campaign Theme
  Sourced_By__c                            reference       Sourced By
  Deal_Reg_Additional_Notification__c      email           Deal Reg Additional Notification
  Business_Validation_Date__c              date            Business Validation Date
  Closed_Lost_Date__c                      date            Closed Lost Date
  Closed_Pending_Date__c                   date            Closed Pending Date
  Closed_Won_Date__c                       date            Closed Won Date
  Contracting_Date__c                      date            Contracting Date
  Pre_Qualification_Date__c                date            Pre-Qualification Date
  Qualification_Date__c                    date            Qualification Date
  Solution_Definition_Date__c              date            Solution Definition Date
  Technical_Validation_Date__c             date            Technical Validation Date
  CS_Risk_Mitigation__c                    textarea        CS Risk Mitigation
  CS_Risk_Reason__c                        textarea        CS Risk Reason
  CS_Sentiment__c                          picklist        CS Sentiment
  Customer_Lifecycle_Stage__c              picklist        Customer Lifecycle Stage
  Expansion_Details__c                     textarea        Expansion Details
  Expansion_Sentiment__c                   picklist        Expansion Sentiment
  Meeting_Cadence__c                       picklist        Meeting Cadence
  POC_Customer_Lead__c                     reference       POC Customer Lead
  POC_Customer_Plan__c                     url             POC Customer Plan
  POC_Customer_has_Tenant_Access__c        boolean         POC: Customer has Tenant Access
  POC_Target_End_Date__c                   date            POC End Date
  POC_Risk_Level__c                        picklist        POC: Risk Level
  POC_Risk_Mitigation__c                   textarea        POC: Risk Mitigation
  POC_Scope__c                             textarea        POC Scope
  POC_Self_Evaluation__c                   boolean         POC: Self Evaluation
  POC_Start_Date__c                        date            POC Targeted Start Date
  POC_Status__c                            picklist        POC Status
  POC_Summary__c                           textarea        POC Summary
  POC_Tenant__c                            reference       POC Workspace
  Replacing_Technology__c                  picklist        Replacing Technology
  Risk_Reason__c                           string          POC: Risk Reason
  Technical_Sentiment__c                   picklist        Technical Sentiment
  Workflow_Building__c                     picklist        Workflow Building
  Competitive__c                           boolean         Competitive
  Customer_Sentiment__c                    string          Customer Sentiment
  POC_TenantID__c                          string          POC TenantID
  POC_Includes_Case_Management__c          boolean         POC: Includes Case Management
  POC_Status_Last_Change_Date__c           date            POC Status Last Change Date
  License_End_Date__c                      date            License End Date
  POC_Actual_End_Date__c                   date            POC Actual End Date
  POC_Next_Steps__c                        textarea        POC Next Steps
  RFP_RFI_Doc__c                           url             RFP/RFI Doc
  Strategic_Customer__c                    boolean         Strategic Customer
  Created_from_Lead__c                     boolean         Created from Lead
  POC_Won__c                               boolean         POC Won
  Qualification_Type__c                    picklist        Qualification Type
  Renewal_ARR_Override__c                  currency        Renewal ARR Override
  Barter_Deal__c                           boolean         Barter Deal
  Playbook_Completion__c                   percent         Playbook Completion %
  Potential_Blockers__c                    textarea        Potential Blockers
  Potential_Leverage_Points__c             textarea        Potential Leverage Points
  Why_Torq__c                              textarea        Why Torq?
  CloneID__c                               string          CloneID
  ID_to_be_Cloned__c                       string          ID to be Cloned
  Champion_Title__c                        string          Champion Title
  Tech_Champion_Title__c                   string          Tech Champion Title
  Economic_Buyer_Title__c                  string          Economic Buyer Title
  POC_Customer_Lead_Title__c               string          POC Customer Lead Title
  Technology_Stack_Roll_Up__c              double          Technology Stack Roll-Up
  Deal_Reg_Managed_Services__c             picklist        Deal Reg: Managed Services?
  Pre_Qual_Meeting_Complete__c             boolean         Pre-Qual Meeting Completed?
  Pre_Qual_Meeting_Date__c                 date            Pre-Qual Meeting Date
  Kickoff_Call_Date__c                     date            Kickoff Call Date
  Operational_Date__c                      date            Operational Date
  How_Did_You_Hear_About_Torq__c           string          How Did You Hear About Torq?
  Teams_Using_Torq__c                      multipicklist   Teams Using Torq
  Filter_del__c                            date            Filter
  Marketing_Source_Type__c                 string          Marketing Source Type
  CS_Next_Steps__c                         textarea        CS Next Steps
  Net_New_ARR2__c                          currency        Net New ARR (forecast)
  Manager_Notes__c                         textarea        Manager Notes
  Outreach_Attributed_Finished_Sequences__c textarea        Attributed Finished Sequences
  Outreach_Last_Touch_Contact__c           reference       Last Touch Contact
  Outreach_Last_Touch_Sequence__c          string          Last Touch Sequence
  Outreach_Sequence_Attributed__c          string          Sequence Attributed?
  Segment__c                               picklist        Segment
  Champion_Next_Steps__c                   textarea        Champion Next Steps
  Champion_Score__c                        double          Champion Score
  Champion_Summary__c                      textarea        Champion Summary
  Close_Plan__c                            url             Torq Kickoff Plan
  Competition_Score_Summary__c             textarea        Competition Score Summary
  Competition_Score__c                     double          Competition Score
  Decision_Criteria_Next_Steps__c          textarea        Decision Criteria Next Steps
  Decision_Criteria_Summary__c             textarea        Decision Criteria Summary
  Decision_Criteria__c                     double          Decision Criteria Score
  Decision_Process_Next_Steps__c           textarea        Decision Process Next Steps
  Decision_Process_Score__c                double          Decision Process Score
  Decision_Process_Summary__c              textarea        Decision Process Summary
  Economic_Buyer_Next_Steps__c             textarea        Economic Buyer Next Steps
  Economic_Buyer_Score__c                  double          Economic Buyer Score
  Economic_Buyer_Summary__c                textarea        Economic Buyer Summary
  Implicate_Pain_Score__c                  double          Implicate Pain Score
  Implicate_Pain_Summary__c                textarea        Implicate Pain Summary
  Metrics_Score__c                         double          Metrics Score
  Metrics_Scoring_Summary__c               textarea        Metrics Scoring Summary
  Org_Chart__c                             url             Org Chart
  MEDDICC_Score__c                         double          MEDDPICC Score
  Most_Recent_Campaign_at_MQL__c           string          Most Recent Campaign at MQL
  Deal_Reg_Approval_Date__c                date            Deal Reg Approval Date
  Blink_Ops__c                             boolean         Blink Ops
  Competing_Against_Checkbox__c            boolean         Tines
  D3_Security__c                           boolean         D3 Security
  DEVO_SOAR__c                             boolean         DEVO SOAR
  FortiSOAR__c                             boolean         FortiSOAR
  Google_Chronicle__c                      boolean         Google Chronicle/Siemplify
  Hive__c                                  boolean         Hive
  Homegrown_Tool__c                        boolean         Homegrown Tool
  IBM_Resilient__c                         boolean         IBM Resilient
  Microsoft__c                             boolean         Microsoft
  No_Existing_Technology__c                boolean         No Existing Technology
  Okta__c                                  boolean         Okta
  PA_XSOAR__c                              boolean         PA-XSOAR
  Rapid7__c                                boolean         Rapid7
  Service_Now__c                           boolean         Service Now
  Splunk_SOAR__c                           boolean         Splunk SOAR
  Swimlane__c                              boolean         Swimlane
  Unknown__c                               boolean         Unknown Competitor
  Workato__c                               boolean         Workato
  Zapier__c                                boolean         Zapier
  Sumo_Logic__c                            boolean         Sumo Logic
  POC_Count__c                             boolean         POC Count
  Bus_Val_Contracting__c                   double          Bus Val-Contracting
  Contract_Close_Pending__c                double          Contract-Close Pending
  Pending_Won__c                           double          Closed Pending -Won
  Pre_Qual_Qual__c                         double          Pre-Qual - Qual
  Qual_Solution_Def__c                     double          Qual-Solution Def
  SD_TV__c                                 double          Solution Def- Tech Val.
  Tech_Val_Bus_Val__c                      double          Tech Val-Bus. Val
  Business_Validation__c                   boolean         Business Validation
  Closed_Pending__c                        boolean         Closed Pending
  Closed_Won__c                            boolean         Closed Won
  Contracting__c                           boolean         Contracting
  Pre_Qualification__c                     boolean         Pre-Qualification
  Qualification__c                         boolean         Qualification
  Solution_Definition__c                   boolean         Solution Definition
  Technical_Validation__c                  boolean         Technical Validation
  Original_Source_Type__c                  string          Original Source Type
  Source_Type__c                           string          Source Type
  subskribe__Billing_Cycle__c              string          Billing Cycle
  subskribe__Non_Recurring_Total__c        currency        Subskribe Non Recurring Total
  subskribe__Order_Average_ARR__c          currency        Subskribe Order Average ARR
  subskribe__Order_Delta_ARR__c            currency        Subskribe Order Delta ARR
  subskribe__Order_Entry_ARR__c            currency        Subskribe Order Entry ARR
  subskribe__Order_Exit_ARR__c             currency        Subskribe Order Exit ARR
  subskribe__Payment_Term__c               string          Payment Term
  subskribe__Recurring_Total__c            currency        Subskribe Recurring Total
  subskribe__Subscription_ARR__c           currency        Subskribe Subscription ARR
  subskribe__Subscription_Average_ARR__c   currency        Subskribe Subscription Average ARR
  subskribe__Subscription_Entry_ARR__c     currency        Subskribe Subscription Entry ARR
  subskribe__Subscription_TCV__c           currency        Subskribe Subscription TCV
  subskribe__Subskribe_ARR_Exit__c         double          Subskribe Subscription ARR Exit (Depr)
  subskribe__Subskribe_Auto_Renewal__c     boolean         Subskribe Auto Renewal
  subskribe__Subskribe_Existing_Subscription_ID__c string          Subskribe Subscription ID
  subskribe__Subskribe_ExitARR__c          currency        Subskribe Subscription Exit ARR
  subskribe__Subskribe_Expected_ARR__c     currency        Subskribe Expected ARR
  subskribe__Subskribe_Opportunity_Link__c url             Subskribe Opportunity Link
  subskribe__Subskribe_OrderTotal__c       currency        Subskribe Order Total
  subskribe__Subskribe_Order_Execution_Date__c date            Subskribe Order Execution Date
  subskribe__Subskribe_Order_Link__c       textarea        Subskribe Order Link
  subskribe__Subskribe_Order_Status__c     picklist        Subskribe Order Status
  subskribe__Subskribe_Order_Total__c      double          Subskribe Order Total (Depr)
  subskribe__Subskribe_Order_Type__c       picklist        Subskribe Order Type
  subskribe__Subskribe_Primary_Order_ID__c string          Subskribe Primary Order ID
  subskribe__Subskribe_Subscription_Link__c url             Subskribe Subscription Link
  subskribe__Subskribe_Term_End_Date__c    date            Subskribe Term End Date
  subskribe__Subskribe_Term_Start_Date__c  date            Subskribe Term Start Date
  ARR_currency__c                          currency        ARR (Currency)
  Subscription__c                          reference       Subscription
  Subskribe_Subscription_ID__c             string          Subskribe Subscription ID
  CS_Manager__c                            string          CS Manager
  CS_Sentiment1__c                         string          CS Sentiment1
  Deal_Reg_Expiration_Warning_75_Days__c   date            Deal Reg Expiration Warning - 75 Days
  Partner_Email__c                         email           Partner Email
  Deal_Reg_Expiration_Warning_75_Days_True__c boolean         Deal Reg Expiration Warning 75 Days True
  Deal_Reg_Expiration_Warning_Sent__c      boolean         Deal Reg Expiration Warning Sent
  Transaction_Type__c                      picklist        Transaction Type
  Is_there_an_RFI_RFP__c                   picklist        Is there an RFI/RFP?
  POC_Hosting__c                           picklist        POC Hosting
  Product_Type__c                          picklist        Product Type
  Were_we_down_selected__c                 picklist        Have we been downselected?
  Description_of_Escalation__c             textarea        Description of General Escalation
  Escalation_Jira_Ticket__c                textarea        General Escalation Jira Ticket
  Escalation__c                            boolean         General Escalation
  Looker_Details__c                        textarea        POC Looker Details
  POC_Manager_Notes__c                     string          POC Manager Notes
  Socrates__c                              boolean         POC Socrates Included
  What_did_they_like__c                    textarea        What did they like?
  What_didn_t_they_like__c                 textarea        What didn't they like?
  Why_did_we_lose__c                       textarea        Why did we lose?
  Why_did_we_win__c                        textarea        Why did we win?
  Last_Session_Summary__c                  textarea        Last Session Summary
  Next_Step_Last_Updated__c                datetime        Next Step Last Updated
  Full_Story_Details__c                    textarea        Full Story Details
  subskribe__Subskribe_Order_Discount_Total__c currency        Subskribe Order Discount Total
  subskribe__Subskribe_Order_Expiration_Date__c date            Subskribe Order Expiration Date
  subskribe__Subskribe_Order_Start_Date_Type__c string          Subskribe Order Start Date Type
  New_Business_Meeting_Count__c            double          XX-New Business Meeting Count
  POC_Usuage__c                            url             POC Usuage
  Net_New_ARR_Discrepancy__c               boolean         Net New ARR Discrepancy
  Paper_Process_Next_Steps__c              textarea        Paper Process Next Steps
  Paper_Process_Score__c                   double          Paper Process Score
  Paper_Process_Summary__c                 textarea        Paper Process Summary
  Procurement_Contact__c                   reference       Procurement Contact
  POC_Kickoff_Call_Date__c                 date            POC Kickoff Call Date
  TSPC__CPDeal__c                          reference       CP: ClosePlan
  TSPC__CPLastOppUpdateDate__c             datetime        CP: Last Opp Update
  TSPC__CPHasDeal__c                       double          CP: Has Deal
  TSPC__CPIsLocalDeal__c                   boolean         CP: Is Local
  TSPC__CPStaging__c                       string          CP: Staging
  peopleai__EngagementLevel__c             double          Engagement Level (People.ai)
  peopleai__FirstTouch__c                  datetime        First Touch (People.ai)
  peopleai__LastEmailReceivedDate__c       datetime        Last Email Received Date (People.ai)
  peopleai__LastEmailReceivedFrom__c       email           Last Email Received From (People.ai)
  peopleai__LastEmailSentDate__c           datetime        Last Email Sent Date (People.ai)
  peopleai__LastEmailSentFrom__c           email           Last Email Sent From (People.ai)
  peopleai__LastMeetingDate__c             datetime        Last Meeting Date (People.ai)
  peopleai__LastTouched__c                 datetime        Last Touch (People.ai)
  peopleai__NextMeetingDate__c             datetime        Next Meeting Date (People.ai)
  peopleai__TimeSpent__c                   double          Time Spent in Seconds (People.ai)
  peopleai__TotalTimeSpent__c              string          Total Time Spent (People.ai)
  Slack_Channel__c                         url             Slack Channel
  Prospect_Usage_Link__c                   url             POC Prospect Usage Link
  Escalation_Status__c                     textarea        General Escalation Status
  Escalation_Slack_Thread__c               url             General Escalation Slack Thread
  Content_Escalation_Slack_Thread__c       url             Content Escalation Slack Thread
  Bug_Escalation_Slack_Thread__c           url             Bug Escalation Slack Thread
  RFE_Escalation_Slack_Thread__c           url             RFE Escalation Slack Thread
  Date_Proposed__c                         date            Date Proposed
  Bug_Escalation_Description__c            textarea        Bug Escalation Description
  Bug_Escalation_Link__c                   url             Bug Escalation Jira Ticket
  Bug_Escalation__c                        boolean         Bug Escalation
  OpportuntyName__c                        string          Opportunty Name
  Content_Escalation_Description__c        textarea        Content Escalation Description
  Content_Escalation_Link__c               url             Content Escalation Link
  Content_Escalation__c                    boolean         Content Escalation
  Escalation_SE_SA__c                      boolean         Escalation SE/SA
  Overlay_Architect__c                     reference       Overlay Architect
  RFE_Escalation_Description__c            textarea        RFE Escalation Description
  RFE_Escalation__c                        url             RFE Escalation Jira Ticket
  Describe_Pain__c                         textarea        Describe Pain
  RFE__c                                   boolean         RFE Escalation
  Roadmap_Escalation_Description__c        textarea        Roadmap Escalation Description
  RoadmapRequest__c                        boolean         Roadmap Request
  Roadmap_Status__c                        textarea        Roadmap Status
  Why_Now__c                               textarea        Why Now?
  AssignedTo__c                            reference       Roadmap Assigned To
  Bug_Escalation_status__c                 picklist        Bug Escalation Status
  Content_Escalation_Status__c             picklist        Content Escalation Status
  RFE_Escalation_status__c                 picklist        RFE Escalation Status
  RoadmapRequest1__c                       picklist        Roadmap Request
  Is_there_a_Compelling_Event__c           picklist        Is there a Compelling Event?
  What_is_the_Compelling_Event__c          textarea        What is the Compelling Event?
  Timing_of_Compelling_Event__c            picklist        Timing of Compelling Event?
  Have_you_tested_your_Champion__c         multipicklist   Have you tested your Champion?
  Personal_Win_for_Champion__c             textarea        Personal Win for Champion?
  Metrics_Defined__c                       picklist        Metrics Defined?
  Describe_Identified_Metrics__c           textarea        Describe Identified Metrics
  Is_Economic_Buyer_Aligned__c             multipicklist   Is Economic Buyer Aligned?
  Has_Budget_been_Confirmed__c             picklist        Has Budget been Confirmed?
  Who_from_Torq_have_they_met_with__c      multipicklist   Who from Torq have they met with?
  Decision_Criteria_Scorecard__c           picklist        Decision Criteria Scorecard
  Competitor_Involved__c                   picklist        Competitor Involved?
  Partner_Role_Summary__c                  picklist        Partner's Role Summary
  Decision_Process__c                      picklist        Decision Process
  WIll_this_be_a_Marketplace_Transaction__c picklist        WIll this be a Marketplace Transaction?
  Paper_Process__c                         picklist        Paper Process
  Where_are_we_at_with_MSA_Negotiations__c multipicklist   Where are we at with MSA Negotiations?
  Competitive_Loss_Vendor__c               picklist        Competitive Loss - Vendor
  SOAR_Renewal_Date__c                     date            SOAR Renewal Date
  Identified_Pain__c                       picklist        Identified Pain
  POC_AI_Summary__c                        textarea        POC: AI Summary
  POC_AI_Next_Steps__c                     textarea        POC: AI Next Steps
  First_Competing_Technology__c            picklist        First Competing Technology
  POC_Second_Competing_Technology__c       picklist        Second Competing Technology
  POC_MSSP_Replacing__c                    textarea        POC MSSP Replacing
  POC_Workspace__c                         url             POC WorkSpace
  POC_Placement__c                         picklist        POC Placement
  Roadmap_Date__c                          date            Roadmap Date
  Marketplace_Co_Sell__c                   boolean         Marketplace Co-Sell?
  POC_Customer_Cloud_Provider__c           picklist        POC Customer Cloud Provider
  POC_Technical_Champion__c                reference       POC Technical Champion
  Channel_Type__c                          picklist        Deal Type
  Channel_Business_Manager__c              reference       Channel Business Manager
  One_Time_Reseller__c                     reference       One - Time Reseller
  Owner_Active__c                          boolean         Owner Active?
  order_form_special_terms__c              textarea        Order Form Special Terms
  Account_Renewal_Uplift__c                percent         Account Renewal Uplift
  Account_Payment_Terms__c                 string          Account Payment Terms
  Push_Count__c                            double          Push Count
  Push_Reason__c                           picklist        Push Reason
  Push_Details__c                          textarea        Push Details
  Last_Push_Date__c                        date            Last Push Date
  Fiscal_Quarter__c                        double          Fiscal Quarter
  Fiscal_Year__c                           double          Fiscal Year
  Account_Billing_Cycle__c                 string          Account Billing Cycle
  Account_Auto_Renewal__c                  boolean         Account Auto-Renewal?
  Account_Renewal_Notice__c                string          Account Renewal Notice
  Hyperautomation_Automation_Building__c   picklist        Hyperautomation - Automation Building
  Hyperautomation_Monitoring_Observabi__c  picklist        Hyperautomation- Monitoring&Observations
  Hyperautomation_Enterprise_Grade__c      picklist        Hyperautomation - Enterprise Grade
  Hyperautomation_Content__c               picklist        Hyperautomation - Content
  HyperSOC_Dashboard_Reporting_c__c        picklist        HyperSOC - Dashboard & Reporting
  HyperSOC_Case_Management__c              picklist        HyperSOC - Case Management
  HyperSOC_Threat_Intel__c                 picklist        HyperSOC -Threat Intel
  HyperSOC_Socrates__c                     picklist        HyperSOC -Socrates
  Cross_pillars_Interact__c                picklist        Cross-pillars        - Interact
  Push_Reason_History__c                   textarea        Push Reason History
  subskribe__Subskribe_Composite_Order_Delta_ARR__c currency        Subskribe Composite Order Delta ARR
  subskribe__Subskribe_Composite_Order_Link__c textarea        Subskribe Composite Order Link
  subskribe__Subskribe_Composite_Order_Total__c currency        Subskribe Composite Order Total
  subskribe__Subskribe_Primary_Composite_Order_ID__c string          Subskribe Primary Composite  Order ID
  SPIFF_Account_ARR_Now__c                 currency        SPIFF Account ARR Now
  Account_ARR_Now_at_Close__c              currency        Account ARR Now at Close
  AI_Agent_BYO__c                          picklist        AI Agent (BYO)
  ROI_Source__c                            picklist        ROI Source
  Processed_for_Campaign_Influence__c      boolean         Processed_for_Campaign_Influence
  Holdover_Approval_Date__c                date            Holdover Approval Date
  Missing_State_Flag_c__c                  boolean         Missing_State_Flag__c
  Assignment_Source_c__c                   picklist        Assignment _Source__c
  CBM_Assignment_Override__c               boolean         CBM Assignment Override
  CBM_Auto_Assignment__c                   boolean         CBM Auto Assignment
  CBM_Auto_Assigned_Date__c                datetime        CBM Auto Assigned Date
  SPIFF_ARR_Baseline_at_Close__c           currency        SPIFF ARR Baseline at Close
  SPIFF_ARR_Baseline_Stamped_On__c         date            SPIFF ARR Baseline Stamped On
  SPIFF_ARR_Baseline_Status__c             picklist        SPIFF ARR Baseline Status
  Temp_ARR_Simulation_Sandbox_Only__c      currency        Temp ARR Simulation (Sandbox Only)
  Global_Channel_Manager__c                reference       Global Channel Manager
  X50_50_Split__c                          picklist        50/50 Split
  Original_Opportunity_Owner__c            reference       Original Opportunity Owner
  POC_Cycle_Start_Date__c                  datetime        POC Cycle Start Date
  Tech_Alliance_Source_Type__c             picklist        Tech Alliance Source Type
  ARR_Tracked__c                           currency        ARR (Tracked)
  SPIFF_Total_ARR_For_SPIFF__c             currency        SPIFF Total ARR For SPIFF
  Spiff_Next_Baseline__c                   currency        Spiff Next Baseline
  SPIFF_Renewal_Baseline__c                currency        SPIFF Renewal Baseline
  Spiff_Annual_Baseline_at_Close__c        currency        Spiff Annual Baseline at Close

================================================================================
MEDDICC-RELATED FIELDS (30)
================================================================================
  Customer_Pain__c                         string          Why do anything?
  Champion__c                              reference       Champion
  Tech_Champion__c                         reference       Tech Champion
  Champion_Title__c                        string          Champion Title
  Tech_Champion_Title__c                   string          Tech Champion Title
  Champion_Next_Steps__c                   textarea        Champion Next Steps
  Champion_Score__c                        double          Champion Score
  Champion_Summary__c                      textarea        Champion Summary
  Competition_Score_Summary__c             textarea        Competition Score Summary
  Competition_Score__c                     double          Competition Score
  Decision_Criteria_Next_Steps__c          textarea        Decision Criteria Next Steps
  Decision_Criteria_Summary__c             textarea        Decision Criteria Summary
  Decision_Criteria__c                     double          Decision Criteria Score
  Decision_Process_Next_Steps__c           textarea        Decision Process Next Steps
  Decision_Process_Score__c                double          Decision Process Score
  Decision_Process_Summary__c              textarea        Decision Process Summary
  Implicate_Pain_Score__c                  double          Implicate Pain Score
  Implicate_Pain_Summary__c                textarea        Implicate Pain Summary
  Metrics_Score__c                         double          Metrics Score
  Metrics_Scoring_Summary__c               textarea        Metrics Scoring Summary
  MEDDICC_Score__c                         double          MEDDPICC Score
  Describe_Pain__c                         textarea        Describe Pain
  Have_you_tested_your_Champion__c         multipicklist   Have you tested your Champion?
  Personal_Win_for_Champion__c             textarea        Personal Win for Champion?
  Metrics_Defined__c                       picklist        Metrics Defined?
  Describe_Identified_Metrics__c           textarea        Describe Identified Metrics
  Decision_Criteria_Scorecard__c           picklist        Decision Criteria Scorecard
  Decision_Process__c                      picklist        Decision Process
  Identified_Pain__c                       picklist        Identified Pain
  POC_Technical_Champion__c                reference       POC Technical Champion

================================================================================
SAMPLE OPPORTUNITY (with populated fields)
================================================================================

Opportunity: BDO UK - PRO - Q3'26 - New
Account: N/A
Stage: Qualification
Amount: $75,000.00

All populated fields:
  ARR_Tracked__c                           = 75000.0
  ARR__c                                   = 0.0
  ARR_currency__c                          = 75000.0
  AccountId                                = 001Jy00000uqMWoIAM
  Account_Auto_Renewal__c                  = False
  Account_Renewal_Uplift__c                = 0.0
  Age__c                                   = 203.0
  Amount                                   = 75000.0
  Barter_Deal__c                           = False
  Blink_Ops__c                             = False
  Bug_Escalation__c                        = False
  Business_Validation__c                   = False
  CBM_Assignment_Override__c               = False
  CBM_Auto_Assignment__c                   = False
  CampaignId                               = 7013h000000RMyBAAW
  Channel_Business_Manager__c              = 005Jy00000EMWsPIAX
  Channel_Manager_Notes__c                 = BDO will start active evaluation in January.
  CloseDate                                = 2026-09-29
  Closed_Pending__c                        = False
  Closed_Won__c                            = False
  Competing_Against_Checkbox__c            = False
  Competitive__c                           = False
  ContactId                                = 003Jy00000pR6YbIAK
  Content_Escalation__c                    = False
  Contracting__c                           = False
  Count_of_Products__c                     = 0.0
  Count_of_Quotes__c                       = 0.0
  CreatedById                              = 005Jy00000EMWsPIAX
  CreatedDate                              = 2025-07-15T10:48:21.000+0000
  Created_from_Lead__c                     = True
  Customer_Sentiment__c                    = <img src="https://torq.file.force.com/sfc/servlet.shepher...
  D3_Security__c                           = False
  DEVO_SOAR__c                             = False
  Deal_Reg_Expiration_Date__c              = 2026-01-30
  Deal_Reg_Expiration_Warning_75_Days_True__c = False
  Deal_Reg_Expiration_Warning_75_Days__c   = 2025-09-10
  Deal_Reg_Expiration_Warning_Sent__c      = True
  Deal_Reg_Expires_Today__c                = False
  Deal_Reg_Managed_Services__c             = No
  Deal_Reg_Number__c                       = 1161.0
  Deal_Reg_Status__c                       = Expired
  Description                              = test3

07.15 JE
Disco & demo with Robbie
Joined by El...
  Escalation_SE_SA__c                      = False
  Escalation__c                            = False
  Fiscal_Quarter__c                        = 3.0
  Fiscal_Year__c                           = 2026.0
  ForecastCategory                         = Pipeline
  ForecastCategoryName                     = Upside
  FortiSOAR__c                             = False
  Gong__Gong_Count__c                      = 1.0
  Google_Chronicle__c                      = False
  HasOpenActivity                          = False
  HasOpportunityLineItem                   = False
  HasOverdueTask                           = False
  Hive__c                                  = False
  Homegrown_Tool__c                        = False
  IBM_Resilient__c                         = False
  ID_to_be_Cloned__c                       = 006Jy00000fxI2vIAE
  Id                                       = 006Jy00000fxI2vIAE
  Include_Won_Upgrade_in_ARR_Calculation__c = False
  IsClosed                                 = False
  IsDeleted                                = False
  IsValidationRuleBypassed__c              = False
  IsWon                                    = False
  LastActivityDate                         = 2025-06-26
  LastAmountChangedHistoryId               = 008Jy00000yscgsIAA
  LastCloseDateChangedHistoryId            = 008Jy00000y73cxIAA
  LastModifiedById                         = 0053h000007vpC6AAI
  LastModifiedDate                         = 2026-01-30T13:00:30.000+0000
  LastStageChangeDate                      = 2025-07-15T11:11:33.000+0000
  LeadSource                               = Deal Registration
  Lead_Source_Detail_Original__c           = Saepio
  Lead_Source_Detail__c                    = Saepio
  Lead_Source_Original__c                  = Deal Registration
  MEDDICC_Score__c                         = 0.0
  Marketplace_Co_Sell__c                   = False
  Microsoft__c                             = False
  Missing_State_Flag_c__c                  = False
  Name                                     = BDO UK - PRO - Q3'26 - New
  Net_New_ARR2__c                          = 75000.0
  Net_New_ARR_Discrepancy__c               = False
  Net_New_ARR__c                           = 75000.0
  New_Business_Meeting_Count__c            = 0.0
  NextStep                                 = 12.05 Eliza to reconnect.
  Next_Step_History_1__c                   = 2025-07-15 12.05 Eliza to reconnect.<br>
  Next_Step_Last_Updated__c                = 2025-07-15T11:11:35.000+0000
  No_Existing_Technology__c                = False
  Okta__c                                  = False
  Open_Net_New_ARR__c                      = 0.0
  OpportunityID_18__c                      = 006Jy00000fxI2vIAE
  OpportunityScorecard_Score__c            = 0.0
  Opportunity_Count__c                     = 1.0
  OpportuntyName__c                        = <a href="/006Jy00000fxI2v" target="_blank">BDO UK - PRO -...
  Original_Source_Type__c                  = Partners
  Outreach_Sequence_Attributed__c          = No
  OwnerId                                  = 005Jy00000CE5lhIAD
  Owner_Active__c                          = True
  PA_XSOAR__c                              = False
  POC_Count__c                             = False
  POC_Customer_has_Tenant_Access__c        = False
  POC_Includes_Case_Management__c          = False
  POC_Self_Evaluation__c                   = False
  POC_Won__c                               = False
  Partner_AE_Email__c                      = eliza@saepio.co.uk
  Partner_AE__c                            = 003Jy00000nizRnIAI
  Partner_Email__c                         = eliza@saepio.co.uk
  Partner_SA__c                            = 003Jy00000kj9B7IAI
  Playbook_Completion__c                   = 0.0
  Pre_Qual_Meeting_Complete__c             = False
  Pre_Qual_Qual__c                         = 0.0
  Pre_Qualification_Date__c                = 2025-07-15
  Pre_Qualification__c                     = True
  Primary_Campaign_Source_Campaign_Type__c = Partners
  Probability                              = 10.0
  Processed_for_Campaign_Influence__c      = False
  Qualification_Date__c                    = 2025-07-15
  Qualification_Type__c                    = Hand-Raise
  Qualification__c                         = True
  Quote_in_Review__c                       = 0.0
  RFE__c                                   = False
  Rapid7__c                                = False
  Renewal_ARR_Override__c                  = 0.0
  Renewal_ARR__c                           = 0.0
  Reseller__c                              = 001Jy00000rh83sIAA
  RoadmapRequest__c                        = False
  SPIFF_Renewal_Baseline__c                = 0.0
  Scorecard_Completion__c                  = 0.0
  Segment__c                               = Managed Partner
  Service_Now__c                           = False
  Socrates__c                              = False
  Solution_Definition__c                   = False
  Source_Type__c                           = Partners
  Sourced_By__c                            = 005Jy00000EMWsPIAX
  Spiff_Next_Baseline__c                   = 75000.0
  Splunk_SOAR__c                           = False
  StageName                                = Qualification
  Strategic_Customer__c                    = False
  Sumo_Logic__c                            = False
  Swimlane__c                              = False
  SystemModstamp                           = 2026-01-30T13:00:30.000+0000
  TSPC__CPHasDeal__c                       = 0.0
  TSPC__CPIsLocalDeal__c                   = False
  Technical_Validation__c                  = False
  Technology_Stack_Roll_Up__c              = 0.0
  Timeline__c                              = 3-6 months
  Transaction_Type__c                      = Partner Sourced
  Type                                     = New
  Unknown__c                               = False
  ValidationBypassDateTime__c              = 2026-01-30T13:00:29.000+0000
  Workato__c                               = False
  Zapier__c                                = False
  adroll__RollWorks_Influenced_Opportunity__c = False
  adroll__RollWorks_Influenced__c          = False
  order_form_special_terms__c              = <p>test6</p>
  subskribe__Billing_Cycle__c              = Yearly
  subskribe__Non_Recurring_Total__c        = 0.0
  subskribe__Order_Average_ARR__c          = 75000.0
  subskribe__Order_Delta_ARR__c            = 75000.0
  subskribe__Order_Entry_ARR__c            = 75000.0
  subskribe__Order_Exit_ARR__c             = 75000.0
  subskribe__Payment_Term__c               = Net 30
  subskribe__Recurring_Total__c            = 75000.0
  subskribe__Subscription_ARR__c           = 0.0
  subskribe__Subscription_Average_ARR__c   = 0.0
  subskribe__Subscription_Entry_ARR__c     = 0.0
  subskribe__Subscription_TCV__c           = 0.0
  subskribe__Subskribe_ARR_Exit__c         = 0.0
  subskribe__Subskribe_Auto_Renewal__c     = True
  subskribe__Subskribe_ExitARR__c          = 0.0
  subskribe__Subskribe_Opportunity_Link__c = https://app.subskribe.com/opportunities/OPTY-JWNMXE4
  subskribe__Subskribe_OrderTotal__c       = 75000.0
  subskribe__Subskribe_Order_Discount_Percent__c = 0.0
  subskribe__Subskribe_Order_Discount_Total__c = 0.0
  subskribe__Subskribe_Order_Expiration_Date__c = 2025-08-24
  subskribe__Subskribe_Order_Link__c       = https://app.subskribe.com/orders/ORD-XP28CK6
  subskribe__Subskribe_Order_Start_Date_Type__c = Fixed
  subskribe__Subskribe_Order_Status__c     = Draft
  subskribe__Subskribe_Order_Type__c       = New
  subskribe__Subskribe_Primary_Order_ID__c = ORD-XP28CK6
  subskribe__Subskribe_Term_End_Date__c    = 2026-07-24
  subskribe__Subskribe_Term_Start_Date__c  = 2025-07-25