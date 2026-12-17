"""Phase 4 verified official central government schemes (retrieved from .gov.in / .nic.in portals)."""

V4_SCHEMES_DATA = [
    {
        "slug": "e-shram-unorganized-workers",
        "official_name": "e-Shram National Database of Unorganised Workers",
        "short_name": "e-Shram Card",
        "category_slug": "employment-skills",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Labour and Employment, Government of India",
        "short_description": "Lifelong 12-digit UAN registration for unorganized and gig workers aged 16-59 (non-EPFO/ESIC, non-taxpayer).",
        "detailed_description": (
            "e-Shram provides unorganized, construction, migrant, domestic, agricultural, and gig/platform workers a unified lifelong "
            "Universal Account Number (UAN) facilitating social security scheme linkages such as PM-SYM, PMSBY, and disaster relief DBT."
        ),
        "intended_beneficiaries": ["Unorganized sector workers", "Gig & platform workers", "Migrant & construction workers"],
        "benefit_summary": "Free registration and lifelong 12-digit UAN card linking social security & accident cover pathways.",
        "financial_limit_display": "Free Registration (UAN + Social Security Linkage)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://eshram.gov.in",
        "official_info_url": "https://eshram.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Not for active EPFO/ESIC members or income tax payers. Helpdesk: 14434 / 1800-889-6811."],
        "uncertainty_notes": "Targeted relief transfers depend on central or state disaster/welfare notifications.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "ई-श्रम कार्ड (e-Shram)", "short_description": "असंगठित और गिग श्रमिकों (आयु 16-59, गैर-EPFO/ESIC/गैर-करदाता) के लिए आजीवन 12 अंकों का UAN पंजीकरण।"},
            "mr": {"short_name": "ई-श्रम कार्ड (e-Shram)", "short_description": "असंघटित व गिग कामगारांसाठी (वय 16-59, गैर-EPFO/ESIC) मोफत आजीवन 12-अंकी UAN नोंदणी."},
        },
        "sources": [
            {
                "source_title": "e-Shram Official Portal",
                "source_url": "https://eshram.gov.in",
                "authority": "Ministry of Labour and Employment",
                "supported_fields": ["eligibility_rules", "benefits", "official_application_url"],
                "excerpt": "Age 16-59, unorganized worker, not EPFO/ESIC member and not an income tax payer; lifelong 12-digit UAN.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_min_16", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 16, "description": "Minimum age 16 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_max_59", "attribute_name": "age", "operator": "less_than_or_equal", "expected_value": 59, "description": "Maximum age 59 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "non_taxpayer", "attribute_name": "is_taxpayer", "operator": "equals", "expected_value": False, "description": "Must not be an income tax payer.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Aadhaar Card & Aadhaar-linked Active Mobile Number", "category": "identity", "is_mandatory": True, "notes": "Required for OTP verification on eshram.gov.in."},
            {"document_name": "Bank Account Passbook / IFSC", "category": "financial", "is_mandatory": True, "notes": "For DBT linkage."},
        ],
        "benefits": [
            {"title": "Lifelong UAN & Social Security Gateway", "benefit_type": "registration", "amount_or_limit": "Free (₹0)", "details": "Single-window access to unorganized worker welfare programmes.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register Free on eshram.gov.in or CSC", "description": "Verify Aadhaar OTP, enter occupation/bank details, and download UAN card.", "portal_url": "https://eshram.gov.in"},
        ],
    },
    {
        "slug": "pm-ujjwala-yojana",
        "official_name": "Pradhan Mantri Ujjwala Yojana (PMUY)",
        "short_name": "PM Ujjwala Yojana (LPG)",
        "category_slug": "women-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Petroleum and Natural Gas",
        "short_description": "Deposit-free LPG connection, pressure regulator, safety hose, free first refill & stove for eligible adult women.",
        "detailed_description": (
            "PMUY provides clean cooking fuel via deposit-free LPG connections to adult women (18+) from eligible poor households "
            "(SC/ST, PMAY-G, AAY, SECC, forest dwellers, MBC) with no existing LPG connection in the household."
        ),
        "intended_beneficiaries": ["Adult women (18+) from eligible poor households without existing LPG"],
        "benefit_summary": "Deposit-free LPG cylinder, regulator, safety hose, DGCC booklet, free first refill, and two-burner stove.",
        "financial_limit_display": "Deposit-Free LPG Connection Kit + 1st Refill & Stove",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://www.pmuy.gov.in",
        "official_info_url": "https://www.pmuy.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Applicant household must not already have any existing LPG connection. Helpdesk: 14428 / 1906."],
        "uncertainty_notes": "Subsequent refill subsidy rates depend on prevailing central cabinet notifications.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम उज्ज्वला योजना", "short_description": "पात्र परिवार की वयस्क महिलाओं (18+) को बिना जमा राशि के LPG कनेक्शन, पहला रिफिल और चूल्हा।"},
            "mr": {"short_name": "पीएम उज्ज्वला योजना", "short_description": "पात्र कुटुंबांतील प्रौढ महिलांना (18+) मोफत ठेव LPG जोडणी, पहिला रिफिल व शेगडी."},
        },
        "sources": [
            {
                "source_title": "PMUY Official Website",
                "source_url": "https://www.pmuy.gov.in",
                "authority": "Ministry of Petroleum and Natural Gas",
                "supported_fields": ["benefits", "eligibility_rules", "required_documents"],
                "excerpt": "Deposit-free LPG connection, regulator, Suraksha hose, DGCC booklet, free first refill and hotplate stove for eligible women 18+.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "adult_woman", "attribute_name": "gender", "operator": "equals", "expected_value": "Female", "description": "Applicant must be an adult woman.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_min_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Minimum age 18 years.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Ration Card / Family Composition Declaration", "category": "family", "is_mandatory": True, "notes": "Confirms household eligibility category."},
            {"document_name": "KYC Form & Aadhaar Proof (Household Adult Members)", "category": "identity", "is_mandatory": True, "notes": "For de-duplication check."},
        ],
        "benefits": [
            {"title": "Deposit-Free LPG Connection & Stove", "benefit_type": "subsidy", "amount_or_limit": "Deposit-Free Kit + 1st Refill", "details": "No security deposit payable to distributor.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Apply on pmuy.gov.in or LPG Distributor", "description": "Choose Indane/Bharatgas/HP Gas and submit KYC + category declaration.", "portal_url": "https://www.pmuy.gov.in"},
        ],
    },
    {
        "slug": "pm-kusum-solar-irrigation",
        "official_name": "Pradhan Mantri Kisan Urja Suraksha evam Utthaan Mahabhiyan (PM-KUSUM)",
        "short_name": "PM-KUSUM Solar Pumps",
        "category_slug": "agriculture-farmers",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of New and Renewable Energy (MNRE)",
        "short_description": "30%-50% Central Financial Assistance + state share for off-grid solar pumps (up to 7.5 HP) and grid-pump solarization.",
        "detailed_description": (
            "PM-KUSUM helps farmers install decentralized solar plants (Component A: 500 kW-2 MW), standalone off-grid solar water pumps "
            "up to 7.5 HP (Component B), and solarize existing grid-connected agriculture pumps (Component C) to lower diesel costs."
        ),
        "intended_beneficiaries": ["Farmers, FPOs, Cooperatives, Water User Associations"],
        "benefit_summary": "30%-50% Central Financial Assistance (plus state contribution) on standalone & grid solar irrigation.",
        "financial_limit_display": "30%-50% CFA Subsidy (Up to 7.5 HP Pumps)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://pmkusum.mnre.gov.in",
        "official_info_url": "https://pmkusum.mnre.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Verify state DISCOM/nodal agency empanelment on pmkusum.mnre.gov.in; beware fake .org/.com registration sites."],
        "uncertainty_notes": "State subsidy top-ups vary by state implementation notification.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम-कुसुम सोलर पंप", "short_description": "7.5 HP तक सोलर पंप और ग्रिड पंप सोलराइजेशन के लिए 30%-50% केंद्रीय सब्सिडी।"},
            "mr": {"short_name": "पीएम-कुसुम सौर पंप", "short_description": "7.5 HP पर्यंत सौर कृषी पंप व सोलरायझेशनसाठी 30%-50% केंद्रीय अनुदान."},
        },
        "sources": [
            {
                "source_title": "PM-KUSUM MNRE Portal",
                "source_url": "https://pmkusum.mnre.gov.in",
                "authority": "MNRE, Government of India",
                "supported_fields": ["benefits", "eligibility_rules"],
                "excerpt": "Component A (500 kW-2 MW plants), Component B (up to 7.5 HP standalone pumps, 30%-50% CFA), Component C (grid pump solarization).",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "farmer_status", "attribute_name": "is_farmer", "operator": "equals", "expected_value": True, "description": "Applicant should be a farmer / landowner / FPO.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Landholding Record / 7/12 Extract", "category": "land", "is_mandatory": True, "notes": "Confirms agricultural land / water source."},
        ],
        "benefits": [
            {"title": "Central Solar Pump Subsidy (Component B & C)", "benefit_type": "subsidy", "amount_or_limit": "30%-50% Central Financial Assistance", "details": "Combined with state subsidy leaves ~20%-40% farmer contribution.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Apply via State Nodal Agency Linked on pmkusum.mnre.gov.in", "description": "Select pump capacity, verify land records, and pay farmer share via official portal.", "portal_url": "https://pmkusum.mnre.gov.in"},
        ],
    },
    {
        "slug": "soil-health-card",
        "official_name": "Soil Health Card (SHC) Scheme",
        "short_name": "Soil Health Card",
        "category_slug": "agriculture-farmers",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Agriculture and Farmers Welfare",
        "short_description": "Crop-wise fertilizer recommendations based on testing 12 soil macro, secondary, micro-nutrients, EC, pH & organic carbon.",
        "detailed_description": (
            "Issues Soil Health Cards evaluating 12 key parameters (N, P, K, S, Zn, Fe, Cu, Mn, B, EC, pH, Organic Carbon) "
            "to reduce excess chemical fertilizer expenses and improve soil productivity."
        ),
        "intended_beneficiaries": ["All Indian farmers across landholdings"],
        "benefit_summary": "Soil nutrient report (12 parameters) + scientific dosage advisory to lower fertilizer input costs.",
        "financial_limit_display": "12-Parameter Soil Test Advisory",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://soilhealth.dac.gov.in",
        "official_info_url": "https://soilhealth.dac.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": [],
        "uncertainty_notes": "Sample collection cycles follow state agriculture department schedules.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "मृदा स्वास्थ्य कार्ड (SHC)", "short_description": "12 मापदंडों की मिट्टी जांच आधारित उर्वरक सलाह।"},
            "mr": {"short_name": "मृदा आरोग्य पत्रिका", "short_description": "12 माती परीक्षण घटकांवर आधारित शास्त्रीय खत सल्ला."},
        },
        "sources": [
            {
                "source_title": "Soil Health Card Portal",
                "source_url": "https://soilhealth.dac.gov.in",
                "authority": "Ministry of Agriculture & Farmers Welfare",
                "supported_fields": ["benefits", "official_info_url"],
                "excerpt": "Assesses 12 parameters (N, P, K, S, Zn, Fe, Cu, Mn, B, EC, pH, OC) for crop-wise fertilizer guidance.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "farmer_only", "attribute_name": "is_farmer", "operator": "equals", "expected_value": True, "description": "Intended for agricultural farm holdings.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Farm Holding / Survey Details", "category": "land", "is_mandatory": False, "notes": "Needed at Soil Testing Lab / portal lookup."},
        ],
        "benefits": [
            {"title": "12-Parameter Soil Advisory", "benefit_type": "advisory", "amount_or_limit": "Laboratory Nutrient Card", "details": "Crop-wise macro and micro-nutrient dosage guidance.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Locate STL or Download Card on soilhealth.dac.gov.in", "description": "Look up soil test cards or nearby Soil Testing Laboratories.", "portal_url": "https://soilhealth.dac.gov.in"},
        ],
    },
    {
        "slug": "startup-india-seed-fund",
        "official_name": "Startup India Seed Fund Scheme (SISFS)",
        "short_name": "Startup India Seed Fund",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "DPIIT, Ministry of Commerce and Industry",
        "short_description": "Up to ₹20 lakh PoC grant and up to ₹50 lakh debt/convertible investment for DPIIT-recognized startups (incorporated <=2 yrs).",
        "detailed_description": (
            "Disbursed via DPIIT-approved incubators to early-stage innovative startups incorporated within 2 years that have not "
            "received more than ₹10 lakh prior monetary government support, supporting PoC validation and market launch."
        ),
        "intended_beneficiaries": ["DPIIT-recognized early-stage Indian startups (incorporated <= 2 years)"],
        "benefit_summary": "Grant up to ₹20 lakh (PoC/prototype) and debt/convertible investment up to ₹50 lakh.",
        "financial_limit_display": "Up to ₹20L Grant + ₹50L Debt/Convertible",
        "is_loan_scheme": True,
        "is_subsidy_scheme": True,
        "official_application_url": "https://seedfund.startupindia.gov.in",
        "official_info_url": "https://seedfund.startupindia.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Incorporated > 2 years ago or already received > ₹10 lakh government grant excluded."],
        "uncertainty_notes": "Selection is competitive through individual DPIIT-approved incubators.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "स्टार्टअप इंडिया सीड फंड", "short_description": "DPIIT-मान्यता प्राप्त स्टार्टअप्स को ₹20 लाख तक अनुदान और ₹50 लाख तक निवेश सहायता।"},
            "mr": {"short_name": "स्टार्टअप इंडिया सीड फंड", "short_description": "DPIIT मान्यताप्राप्त स्टार्टअप्सना ₹20 लाखांपर्यंत अनुदान व ₹50 लाखांपर्यंत निधी."},
        },
        "sources": [
            {
                "source_title": "Startup India Seed Fund Portal",
                "source_url": "https://seedfund.startupindia.gov.in",
                "authority": "DPIIT, Ministry of Commerce and Industry",
                "supported_fields": ["financial_limit_display", "eligibility_rules", "benefits"],
                "excerpt": "DPIIT-recognized startups incorporated <=2 yrs, >=51% Indian shareholding; up to ₹20 lakh grant and ₹50 lakh debt/convertible.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "biz_owner", "attribute_name": "owns_business", "operator": "equals", "expected_value": True, "description": "Applicant represents a startup entity.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "DPIIT Startup Recognition Certificate", "category": "business", "is_mandatory": True, "notes": "Mandatory before incubator application."},
        ],
        "benefits": [
            {"title": "Proof of Concept Grant + Scaling Investment", "benefit_type": "grant_and_debt", "amount_or_limit": "₹20L Grant + ₹50L Convertible/Debt", "details": "Released in milestones via approved incubators.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Select Incubators on seedfund.startupindia.gov.in", "description": "Obtain DPIIT recognition and submit pitch deck to up to eligible approved incubators.", "portal_url": "https://seedfund.startupindia.gov.in"},
        ],
    },
    {
        "slug": "svamitva-rural-property-card",
        "official_name": "SVAMITVA Scheme (Survey of Villages Abadi and Mapping with Improvised Technology in Village Areas)",
        "short_name": "SVAMITVA Property Card",
        "category_slug": "rural-development",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Panchayati Raj & Survey of India",
        "short_description": "Drone-surveyed legal Abadi Property Cards (Record of Rights) enabling bank credit & clear titles in rural villages.",
        "detailed_description": (
            "Uses CORS network and high-precision drone surveys across rural inhabited (Abadi) areas to issue official Property Cards "
            "that enable property-backed bank loans and reduce village land boundary disputes."
        ),
        "intended_beneficiaries": ["Rural residential homeowners in Abadi village areas"],
        "benefit_summary": "Official rural Abadi Property Card usable for credit collateral and clear title verification.",
        "financial_limit_display": "Legal Rural Property Title Card",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://svamitva.nic.in",
        "official_info_url": "https://svamitva.nic.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Rollout schedule depends on state revenue & panchayat drone survey completion in your district."],
        "uncertainty_notes": "Check state revenue portals linked via svamitva.nic.in for village-wise completion status.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "स्वामित्व प्रॉपर्टी कार्ड", "short_description": "ग्रामीण आबादी क्षेत्र के घरों के लिए ड्रोन-सर्वे आधारित कानूनी प्रॉपर्टी कार्ड।"},
            "mr": {"short_name": "स्वामित्व मालमत्ता पत्रक", "short_description": "ग्रामीण गावठाण घरांसाठी ड्रोन सर्वेक्षण आधारित कायदेशीर मालमत्ता कार्ड."},
        },
        "sources": [
            {
                "source_title": "SVAMITVA Official Portal",
                "source_url": "https://svamitva.nic.in",
                "authority": "Ministry of Panchayati Raj",
                "supported_fields": ["benefits", "official_info_url"],
                "excerpt": "Drone-mapped rural inhabited Abadi areas; official Property Cards for Record of Rights and bank credit.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "rural_loc", "attribute_name": "residence_type", "operator": "equals", "expected_value": "rural", "description": "Applies to inhabited rural village Abadi areas.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Gram Panchayat / Revenue Possession Reference", "category": "land", "is_mandatory": False, "notes": "Verified locally during Choona marking & survey."},
        ],
        "benefits": [
            {"title": "Official Rural Property Card", "benefit_type": "legal_title", "amount_or_limit": "Record of Rights Card", "details": "Facilitates formal property monetization with banks.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Track Village Survey & Download via svamitva.nic.in", "description": "Check district/tehsil/village survey progress and linked state portal.", "portal_url": "https://svamitva.nic.in"},
        ],
    },
    {
        "slug": "nsap-indira-gandhi-widow-pension",
        "official_name": "Indira Gandhi National Widow Pension Scheme (IGNWPS - NSAP)",
        "short_name": "IGNWPS Widow Pension",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Rural Development (NSAP)",
        "short_description": "Monthly social pension for BPL widows aged 40-79 years (₹300/month central base + state top-up; ₹500 central at 80+).",
        "detailed_description": (
            "Part of the National Social Assistance Programme (NSAP), IGNWPS provides central pension support of ₹300/month (40-79 yrs) "
            "and ₹500/month (80+ yrs) to widows in BPL households, typically topped up by state social welfare budgets."
        ),
        "intended_beneficiaries": ["Widows aged 40-79+ belonging to BPL households"],
        "benefit_summary": "₹300/month central share (40-79 yrs), ₹500/month (80+ yrs) + state top-up via DBT.",
        "financial_limit_display": "₹300-₹500/mo Central Share (+ State Top-up)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://nsap.nic.in",
        "official_info_url": "https://nsap.nic.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Requires BPL household status per state BPL list."],
        "uncertainty_notes": "Total monthly credit varies widely depending on your state government's top-up share.",
        "faqs": [],
        "translations": {},
        "sources": [
            {
                "source_title": "NSAP Official Portal",
                "source_url": "https://nsap.nic.in",
                "authority": "Ministry of Rural Development",
                "supported_fields": ["eligibility_rules", "benefits"],
                "excerpt": "Widows aged 40-79 in BPL households receive ₹300/mo central share (₹500/mo at 80+), plus state top-up.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "female_gender", "attribute_name": "gender", "operator": "equals", "expected_value": "Female", "description": "Applicant must be a widow.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_40_plus", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 40, "description": "Minimum age 40 years.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Husband Death Certificate & BPL Card Proof", "category": "identity", "is_mandatory": True, "notes": "Submit via Gram Panchayat / Urban Body / e-District."},
        ],
        "benefits": [
            {"title": "Monthly Widow Pension", "benefit_type": "pension", "amount_or_limit": "₹300/mo Central + State Top-up", "details": "Direct Benefit Transfer to bank/post office.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Apply via Local Body / State Portal & Track at nsap.nic.in", "description": "Submit offline at Gram Panchayat/ULB or state social welfare portal.", "portal_url": "https://nsap.nic.in"},
        ],
    },
    {
        "slug": "nsap-indira-gandhi-old-age-pension",
        "official_name": "Indira Gandhi National Old Age Pension Scheme (IGNOAPS - NSAP)",
        "short_name": "IGNOAPS Senior Pension",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Rural Development (NSAP)",
        "short_description": "Monthly old-age social pension for BPL citizens aged 60+ (₹200/mo for 60-79 yrs, ₹500/mo for 80+ central base + state top-up).",
        "detailed_description": (
            "IGNOAPS provides non-contributory old-age financial security to BPL citizens aged 60 years and older with central "
            "assistance supplemented by state government pension contributions."
        ),
        "intended_beneficiaries": ["Senior citizens aged 60+ in BPL households"],
        "benefit_summary": "₹200/month central share (60-79 yrs) and ₹500/month (80+ yrs), plus state top-up.",
        "financial_limit_display": "₹200-₹500/mo Central Share (+ State Top-up)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://nsap.nic.in",
        "official_info_url": "https://nsap.nic.in",
        "verification_status": "VERIFIED",
        "exclusions": ["BPL household eligibility criterion applies."],
        "uncertainty_notes": "Total payout depends on respective State Social Welfare top-up.",
        "faqs": [],
        "translations": {},
        "sources": [
            {
                "source_title": "NSAP Portal — IGNOAPS",
                "source_url": "https://nsap.nic.in",
                "authority": "Ministry of Rural Development",
                "supported_fields": ["eligibility_rules", "benefits"],
                "excerpt": "BPL citizens 60-79 receive ₹200/mo central base and 80+ receive ₹500/mo central base plus state top-ups.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "senior_60", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 60, "description": "Applicant must be at least 60 years old.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Age Proof & BPL Ration Card", "category": "identity", "is_mandatory": True, "notes": "Verify at Gram Panchayat / ULB."},
        ],
        "benefits": [
            {"title": "Old Age Pension", "benefit_type": "pension", "amount_or_limit": "₹200-₹500/mo Central + State Share", "details": "Credited via DBT.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Submit Application locally & Track on nsap.nic.in", "description": "Verify BPL status and bank account seeding.", "portal_url": "https://nsap.nic.in"},
        ],
    },
    {
        "slug": "udid-unique-disability-id",
        "official_name": "Unique Disability ID (UDID) & Disability Certificate Project",
        "short_name": "UDID Disability Card",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "DEPwD, Ministry of Social Justice & Empowerment",
        "short_description": "Pan-India digital Disability Certificate and UDID Card covering 21 benchmark disabilities under RPwD Act 2016.",
        "detailed_description": (
            "Issues a nationally valid digital UDID card and Disability Certificate after evaluation by an authorized government "
            "Medical Board, streamlining pensions, assistive devices, travel concessions, scholarships, and reservations."
        ),
        "intended_beneficiaries": ["Indian citizens with any of the 21 recognized benchmark disabilities"],
        "benefit_summary": "Pan-India valid Disability Certificate + UDID card enabling welfare, pension, assistive device & travel benefits.",
        "financial_limit_display": "Free Pan-India UDID Card",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://www.swavlambancard.gov.in",
        "official_info_url": "https://www.swavlambancard.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Requires clinical evaluation by State/UT notified Medical Board."],
        "uncertainty_notes": "Assessment scheduling depends on the selected district government hospital UDID cell.",
        "faqs": [],
        "translations": {},
        "sources": [
            {
                "source_title": "Swavlamban UDID Portal",
                "source_url": "https://www.swavlambancard.gov.in",
                "authority": "DEPwD, Ministry of Social Justice & Empowerment",
                "supported_fields": ["eligibility_rules", "application_steps", "benefits"],
                "excerpt": "Covers 21 benchmark disabilities under RPwD Act 2016; pan-India digital certificate & UDID dispatched free after Medical Board assessment.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "disability_flag", "attribute_name": "disability_status", "operator": "equals", "expected_value": True, "description": "Applicant has a recognized disability condition for Medical Board evaluation.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Medical Reports & Identity Proof", "category": "health", "is_mandatory": True, "notes": "Reviewed by district Medical Board."},
        ],
        "benefits": [
            {"title": "National UDID Card", "benefit_type": "identity_benefit", "amount_or_limit": "Free Digital & Physical Card", "details": "Single pan-India disability verification credential.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Apply Online on swavlambancard.gov.in", "description": "Submit application, select district hospital, and attend Medical Board evaluation.", "portal_url": "https://www.swavlambancard.gov.in"},
        ],
    },
]
