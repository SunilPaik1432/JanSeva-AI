"""Curated, source-grounded government scheme records for JanSeva AI.

All official URLs, limits, and rules included here are grounded in official
Indian government portals retrieved on 2026-12-17. Any rule or limit that could
not be confirmed is marked as unknown / unverified and excluded from definitive
eligibility determinations.
"""

from app.services.scheme_seed_data_extra import EXTRA_CATEGORIES, EXTRA_SCHEMES_DATA
from app.services.scheme_seed_data_p3 import PHASE3_SCHEMES_DATA
from app.services.scheme_seed_data_v4 import V4_SCHEMES_DATA
from app.services.scheme_seed_data_v5 import V5_SCHEMES_DATA

RETRIEVAL_DATE_ISO = "2026-12-17"

CATEGORIES = [
    {
        "slug": "business-entrepreneurship",
        "name": "Business & Entrepreneurship",
        "name_hi": "व्यवसाय और उद्यमिता",
        "name_mr": "व्यवसाय आणि उद्योजकता",
        "description": "MSME loans, self-employment subsidies, artisan credit, and business registration.",
        "icon_name": "Briefcase",
    },
    {
        "slug": "education-scholarships",
        "name": "Education & Scholarships",
        "name_hi": "शिक्षा और छात्रवृत्ति",
        "name_mr": "शिक्षण आणि शिष्यवृत्ती",
        "description": "Central and state scholarship portals, tuition freeships, and student support.",
        "icon_name": "GraduationCap",
    },
    {
        "slug": "agriculture-farmers",
        "name": "Agriculture & Farmers",
        "name_hi": "कृषि और किसान",
        "name_mr": "शेती आणि शेतकरी",
        "description": "Income support, crop insurance, and low-interest agricultural credit.",
        "icon_name": "Sprout",
    },
    {
        "slug": "employment-skills",
        "name": "Employment & Skill Development",
        "name_hi": "रोजगार और कौशल विकास",
        "name_mr": "रोजगार आणि कौशल्य विकास",
        "description": "Free job portals, skill certification, and stipend-supported apprenticeships.",
        "icon_name": "Wrench",
    },
    {
        "slug": "social-welfare-housing",
        "name": "Social Welfare, Health & Housing",
        "name_hi": "सामाजिक कल्याण, स्वास्थ्य और आवास",
        "name_mr": "सामाजिक कल्याण, आरोग्य आणि निवारा",
        "description": "Health cover, pension security, and affordable housing assistance.",
        "icon_name": "HeartHandshake",
    },
]

SCHEMES_DATA = [
    {
        "slug": "pm-mudra-yojana",
        "official_name": "Pradhan Mantri MUDRA Yojana (PMMY)",
        "short_name": "PM MUDRA Yojana",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Department of Financial Services, Ministry of Finance, Government of India",
        "short_description": "Collateral-free institutional credit up to ₹20 lakh for non-corporate, non-farm micro and small enterprises.",
        "detailed_description": (
            "Pradhan Mantri MUDRA Yojana facilitates collateral-free micro-enterprise loans through Member Lending Institutions "
            "(commercial banks, RRBs, small finance banks, NBFCs, and MFIs) across Manufacturing, Processing, Trading, Services, "
            "and activities allied to agriculture."
        ),
        "intended_beneficiaries": ["Small business owners", "Micro entrepreneurs", "Sole proprietors", "Artisans & traders"],
        "benefit_summary": "Collateral-free loans across four tiers: Shishu (up to ₹50,000), Kishore (₹50,001 to ₹5 lakh), Tarun (₹5,00,001 to ₹10 lakh), and Tarun Plus (above ₹10 lakh up to ₹20 lakh for repeat Tarun repayers).",
        "financial_limit_display": "Up to ₹20,00,000 (Shishu / Kishore / Tarun / Tarun Plus)",
        "is_loan_scheme": True,
        "is_subsidy_scheme": False,
        "official_application_url": "https://www.jansamarth.in",
        "official_info_url": "https://www.myscheme.gov.in/schemes/pmmy",
        "verification_status": "VERIFIED",
        "exclusions": [
            "Personal or consumption loans are strictly excluded.",
            "Applicants who have defaulted with any bank or financial institution are ineligible.",
            "Tarun Plus (above ₹10 lakh to ₹20 lakh) is only for borrowers who previously availed and repaid a Tarun loan.",
        ],
        "uncertainty_notes": "Interest rates vary by lending bank/NBFC as per RBI guidelines; exact interest rate is not fixed centrally.",
        "faqs": [
            {"q": "Is collateral required for PMMY loans?", "a": "No, loans across Shishu, Kishore, Tarun, and Tarun Plus are collateral-free and backed by CGFMU."},
            {"q": "Where can citizens apply online?", "a": "Applications can be initiated via the official JanSamarth portal (jansamarth.in) or directly at participating banks."},
        ],
        "translations": {
            "hi": {
                "short_name": "पीएम मुद्रा योजना (PMMY)",
                "short_description": "गैर-कॉर्पोरेट, गैर-कृषि सूक्ष्म और लघु उद्यमों के लिए ₹20 लाख तक का बिना गारंटी संस्थागत ऋण।",
                "benefit_summary": "चार श्रेणियों में बिना गारंटी ऋण: शिशु (₹50,000 तक), किशोर (₹5 लाख तक), तरुण (₹10 लाख तक), और तरुण प्लस (₹20 लाख तक)।",
            },
            "mr": {
                "short_name": "पीएम मुद्रा योजना (PMMY)",
                "short_description": "गैर-कॉर्पोरेट, बिगर-शेती सूक्ष्म आणि लघु उद्योगांसाठी ₹20 लाखांपर्यंत तारणमुक्त कर्ज.",
                "benefit_summary": "चार टप्प्यांमध्ये तारणमुक्त कर्ज: शिशू (₹50,000 पर्यंत), किशोर (₹5 लाखांपर्यंत), तरुण (₹10 लाखांपर्यंत), आणि तरुण प्लस (₹20 लाखांपर्यंत).",
            },
        },
        "sources": [
            {
                "source_title": "JanSamarth Official Credit Portal — PMMY Guidelines",
                "source_url": "https://www.jansamarth.in",
                "authority": "Department of Financial Services, Ministry of Finance",
                "supported_fields": ["financial_limit_display", "eligibility_rules", "official_application_url"],
                "excerpt": "Covers non-corporate, non-farm income-generating micro-units across Shishu, Kishore, Tarun, and Tarun Plus tiers.",
                "verification_status": "VERIFIED",
            },
            {
                "source_title": "myScheme Portal — Pradhan Mantri MUDRA Yojana",
                "source_url": "https://www.myscheme.gov.in",
                "authority": "Government of India",
                "supported_fields": ["short_description", "intended_beneficiaries", "exclusions"],
                "excerpt": "Collateral-free loans for manufacturing, processing, trading, services, and allied agriculture activities.",
                "verification_status": "VERIFIED",
            },
        ],
        "rules": [
            {
                "rule_key": "age_adult",
                "attribute_name": "age",
                "operator": "greater_than_or_equal",
                "expected_value": 18,
                "description": "Applicant should be an adult Indian citizen (18+ years) operating or planning an income-generating micro-enterprise.",
                "is_mandatory": True,
                "is_verified": True,
            },
            {
                "rule_key": "business_intent",
                "attribute_name": "owns_business",
                "operator": "equals",
                "expected_value": True,
                "description": "Must operate or plan a non-corporate, non-farm income-generating micro or small enterprise.",
                "is_mandatory": True,
                "is_verified": True,
            },
            {
                "rule_key": "enterprise_sector",
                "attribute_name": "enterprise_type",
                "operator": "in",
                "expected_value": ["manufacturing", "service", "trading", "artisan", "allied_agriculture"],
                "description": "Activity must be in manufacturing, processing, trading, services, or allied agriculture.",
                "is_mandatory": False,
                "is_verified": True,
            },
        ],
        "documents": [
            {"document_name": "Government-issued Identity Proof (e.g., Voter ID / Driving License / Passport / Aadhaar)", "category": "identity", "is_mandatory": True, "notes": "Do not share Aadhaar/PAN on unofficial portals.", "is_sensitive_identifier": True},
            {"document_name": "Address Proof (Utility Bill / Ration Card / Domicile)", "category": "address", "is_mandatory": True, "notes": "Current residence or business address proof."},
            {"document_name": "Business Plan / Project Report & Equipment Quotation", "category": "business", "is_mandatory": True, "notes": "Required especially for Kishore, Tarun, and Tarun Plus loans."},
            {"document_name": "Udyam Registration / Local Business License (if available)", "category": "business", "is_mandatory": False, "notes": "Helpful for existing micro-enterprises."},
            {"document_name": "Bank Statement (Last 6 months, if existing business)", "category": "income", "is_mandatory": False, "notes": "Requested by Member Lending Institutions during underwriting."},
        ],
        "benefits": [
            {"title": "Shishu Tier Loan", "benefit_type": "loan", "amount_or_limit": "Up to ₹50,000", "details": "For nascent or startup micro-units.", "is_verified": True},
            {"title": "Kishore Tier Loan", "benefit_type": "loan", "amount_or_limit": "₹50,001 to ₹5,00,000", "details": "For growing micro-units needing equipment or working capital.", "is_verified": True},
            {"title": "Tarun Tier Loan", "benefit_type": "loan", "amount_or_limit": "₹5,00,001 to ₹10,00,000", "details": "For established micro-enterprises scaling operations.", "is_verified": True},
            {"title": "Tarun Plus Tier Loan", "benefit_type": "loan", "amount_or_limit": "Above ₹10,00,000 up to ₹20,00,000", "details": "For entrepreneurs who previously availed and successfully repaid a Tarun loan.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Prepare Business Plan", "description": "Outline your business activity, cost of equipment/working capital, and select Shishu/Kishore/Tarun tier.", "portal_url": "https://www.jansamarth.in"},
            {"step_number": 2, "title": "Register on JanSamarth or Visit Bank", "description": "Submit a formal application online on JanSamarth (jansamarth.in) or at a nearby commercial bank/RRB/NBFC.", "portal_url": "https://www.jansamarth.in"},
            {"step_number": 3, "title": "Bank Verification & Sanction", "description": "The lending institution assesses credit history and project viability before sanctioning the loan.", "portal_url": "https://www.jansamarth.in"},
        ],
    },
    {
        "slug": "pmegp-kvic",
        "official_name": "Prime Minister's Employment Generation Programme (PMEGP)",
        "short_name": "PMEGP Subsidy Scheme",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of MSME & Khadi and Village Industries Commission (KVIC)",
        "short_description": "Credit-linked margin money subsidy (15% to 35%) for setting up new micro-enterprises in manufacturing and service sectors.",
        "detailed_description": (
            "PMEGP is a central credit-linked subsidy programme implemented nationally by KVIC. "
            "New self-employment ventures receive 15%-35% margin money subsidy depending on urban/rural location and social category, "
            "with no income ceiling limit."
        ),
        "intended_beneficiaries": ["Aspiring entrepreneurs", "Rural & urban youth", "SHGs & cooperative societies", "Special category applicants"],
        "benefit_summary": "Margin money subsidy of 15% (Urban General) to 35% (Rural Special Category). Max 1st project cost: ₹50 lakh (Manufacturing) and ₹20 lakh (Service/Business).",
        "financial_limit_display": "Project cost up to ₹50 lakh (Mfg) / ₹20 lakh (Service); 15%-35% subsidy",
        "is_loan_scheme": True,
        "is_subsidy_scheme": True,
        "official_application_url": "https://pmegp.msme.gov.in",
        "official_info_url": "https://msme.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": [
            "Existing units that already availed government subsidies under PMRY, REGP, or similar schemes are ineligible for a 1st loan.",
            "Projects exceeding ₹10 lakh (Manufacturing) or ₹5 lakh (Service) require minimum 8th standard pass.",
        ],
        "uncertainty_notes": "Bank term-loan interest rates depend on the financing bank.",
        "faqs": [
            {"q": "Is there an income ceiling for PMEGP?", "a": "No, there is no income ceiling limit for PMEGP eligibility."},
            {"q": "What is the subsidy rate?", "a": "General category: 15% urban / 25% rural. Special category (SC/ST/OBC/Minorities/Women/Ex-servicemen/Divyang): 25% urban / 35% rural."},
        ],
        "translations": {
            "hi": {
                "short_name": "प्रधानमंत्री रोजगार सृजन कार्यक्रम (PMEGP)",
                "short_description": "विनिर्माण और सेवा क्षेत्र में नए सूक्ष्म उद्यम स्थापित करने के लिए 15% से 35% मार्जिन मनी सब्सिडी।",
                "benefit_summary": "विनिर्माण के लिए ₹50 लाख और सेवा के लिए ₹20 लाख तक परियोजना लागत पर 15%-35% सब्सिडी।",
            },
            "mr": {
                "short_name": "पंतप्रधान रोजगार निर्मिती कार्यक्रम (PMEGP)",
                "short_description": "उत्पादन आणि सेवा क्षेत्रात नवीन सूक्ष्म उद्योग सुरू करण्यासाठी 15% ते 35% मार्जिन मनी अनुदान.",
                "benefit_summary": "उत्पादन प्रकल्पासाठी ₹50 लाख आणि सेवा प्रकल्पासाठी ₹20 लाखांपर्यंत प्रकल्प खर्चावर 15%-35% अनुदान.",
            },
        },
        "sources": [
            {
                "source_title": "Ministry of MSME — PMEGP Portal & Guidelines",
                "source_url": "https://pmegp.msme.gov.in",
                "authority": "Ministry of MSME / KVIC",
                "supported_fields": ["financial_limit_display", "eligibility_rules", "benefits"],
                "excerpt": "18+ age, no income ceiling, 8th pass for >₹10L mfg / >₹5L service, 15%-35% margin money subsidy.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "min_age_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Applicant must be at least 18 years old.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "new_enterprise", "attribute_name": "owns_business", "operator": "equals", "expected_value": True, "description": "Applicable to new self-employment enterprise proposals.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Detailed Project Report (DPR)", "category": "business", "is_mandatory": True, "notes": "Includes machinery, capital expenditure, and working capital estimates."},
            {"document_name": "Educational Qualification Certificate (8th pass or higher for >₹10L Mfg / >₹5L Service)", "category": "education", "is_mandatory": False, "notes": "Mandatory only above specified project thresholds."},
            {"document_name": "Caste / Special Category Certificate (if claiming 25%/35% subsidy)", "category": "identity", "is_mandatory": False, "notes": "Required for SC/ST/OBC/Minority/Ex-servicemen/Divyang categories."},
            {"document_name": "Rural Area Certificate (if applying under Rural subsidy rate)", "category": "address", "is_mandatory": False, "notes": "Issued by competent local authority."},
        ],
        "benefits": [
            {"title": "Margin Money Subsidy", "benefit_type": "subsidy", "amount_or_limit": "15% to 35% of project cost", "details": "General: 15% Urban / 25% Rural; Special Category: 25% Urban / 35% Rural.", "is_verified": True},
            {"title": "Maximum Eligible Project Cost (1st Loan)", "benefit_type": "loan", "amount_or_limit": "₹50 lakh (Mfg) / ₹20 lakh (Service)", "details": "Beneficiary contributes 10% (General) or 5% (Special Category); bank funds the remainder.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Apply Online on PMEGP e-Portal", "description": "Fill the application form at pmegp.msme.gov.in and select KVIC/KVIB/DIC implementing agency.", "portal_url": "https://pmegp.msme.gov.in"},
            {"step_number": 2, "title": "Screening & Bank Forwarding", "description": "Implementing agency reviews the project proposal and forwards it to the selected bank.", "portal_url": "https://pmegp.msme.gov.in"},
            {"step_number": 3, "title": "EDP Training & Margin Money Release", "description": "Complete Entrepreneurship Development Programme (EDP) training before loan disbursement and subsidy lock-in.", "portal_url": "https://pmegp.msme.gov.in"},
        ],
    },
    {
        "slug": "maharashtra-cmegp",
        "official_name": "Chief Minister Employment Generation Programme (CMEGP Maharashtra)",
        "short_name": "Maharashtra CMEGP",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "state",
        "state_name": "Maharashtra",
        "responsible_authority": "Directorate of Industries, Government of Maharashtra",
        "short_description": "Maharashtra state credit-linked subsidy (15% to 35%) for setting up new manufacturing or service enterprises.",
        "detailed_description": (
            "CMEGP Maharashtra supports residents of Maharashtra aged 18-45 (with 5-year relaxation for special categories) "
            "to launch new micro and small ventures up to ₹50 lakh (manufacturing) or ₹20 lakh (service/agro-based)."
        ),
        "intended_beneficiaries": ["Maharashtra residents", "New entrepreneurs aged 18-45", "Women & special categories"],
        "benefit_summary": "15% to 35% margin money subsidy with 5%-10% beneficiary contribution; up to ₹50 lakh (Mfg) / ₹20 lakh (Service).",
        "financial_limit_display": "Up to ₹50 lakh (Mfg) / ₹20 lakh (Service); 15%-35% subsidy",
        "is_loan_scheme": True,
        "is_subsidy_scheme": True,
        "official_application_url": "https://maha-cmegp.gov.in",
        "official_info_url": "https://www.myscheme.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": [
            "Existing units or expansion projects are ineligible (new ventures only).",
            "Only one person per family (husband and wife) can avail CMEGP.",
            "Negative-list activities such as liquor hotels, tobacco, and primary crop farming are excluded.",
        ],
        "uncertainty_notes": "Final sanction depends on District Task Force Committee and participating bank evaluation.",
        "faqs": [
            {"q": "Who can apply for CMEGP Maharashtra?", "a": "Maharashtra residents aged 18-45 (up to 50 for special categories) launching a new venture."},
        ],
        "translations": {
            "hi": {"short_name": "महाराष्ट्र सीएमईजीपी (CMEGP)", "short_description": "महाराष्ट्र के निवासियों के लिए नए सूक्ष्म उद्यमों हेतु 15% से 35% सरकारी सब्सिडी ऋण योजना।"},
            "mr": {"short_name": "मुख्यमंत्री रोजगार निर्मिती कार्यक्रम (CMEGP)", "short_description": "महाराष्ट्रातील रहिवाशांसाठी नवीन सूक्ष्म व लघु उद्योगांकरिता 15% ते 35% अनुदान योजना."},
        },
        "sources": [
            {
                "source_title": "Government of Maharashtra — CMEGP Official Portal",
                "source_url": "https://maha-cmegp.gov.in",
                "authority": "Government of Maharashtra",
                "supported_fields": ["eligibility_rules", "benefits", "official_application_url"],
                "excerpt": "Age 18-45, Maharashtra domicile, 7th pass >₹10L, 10th pass >₹25L, 15%-35% subsidy.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "mh_state", "attribute_name": "state", "operator": "equals", "expected_value": "Maharashtra", "description": "Applicant must be domiciled/resident in Maharashtra.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_min_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Minimum age is 18 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_max_50", "attribute_name": "age", "operator": "less_than_or_equal", "expected_value": 50, "description": "Standard age limit 45 years (up to 50 years with special category relaxation).", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Maharashtra Domicile / Birth / School Leaving Certificate", "category": "address", "is_mandatory": True, "notes": "Proof of Maharashtra residence."},
            {"document_name": "Educational Marksheet (7th pass >₹10L / 10th pass >₹25L)", "category": "education", "is_mandatory": False, "notes": "Based on project cost bracket."},
            {"document_name": "Project Report & Machinery Quotation", "category": "business", "is_mandatory": True, "notes": "Required for bank appraisal."},
        ],
        "benefits": [
            {"title": "State Margin Money Subsidy", "benefit_type": "subsidy", "amount_or_limit": "15% to 35% of project cost", "details": "Urban: 15% Gen / 25% Special; Rural: 25% Gen / 35% Special.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register at maha-cmegp.gov.in", "description": "Create applicant profile and upload project report and domicile proof.", "portal_url": "https://maha-cmegp.gov.in"},
            {"step_number": 2, "title": "DIC / KVIB Scrutiny & Bank Appraisal", "description": "District Task Force reviews application before forwarding to chosen bank.", "portal_url": "https://maha-cmegp.gov.in"},
        ],
    },
    {
        "slug": "pm-vishwakarma",
        "official_name": "PM Vishwakarma Scheme",
        "short_name": "PM Vishwakarma",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Micro, Small and Medium Enterprises (MoMSME), Government of India",
        "short_description": "End-to-end recognition, ₹15,000 toolkit e-voucher, skill training, and 5% concessional loans up to ₹3 lakh for 18 traditional artisan trades.",
        "detailed_description": (
            "PM Vishwakarma supports artisans and craftspeople engaged in 18 traditional family-based trades (such as carpenter, blacksmith, "
            "potter, tailor, barber, goldsmith, cobbler, mason, washerman) in the unorganized sector."
        ),
        "intended_beneficiaries": ["Traditional artisans", "Craftspeople in 18 notified trades", "Self-employed unorganized workers"],
        "benefit_summary": "PM Vishwakarma certificate & ID, ₹15,000 toolkit e-voucher, and collateral-free enterprise loans up to ₹3 lakh (₹1L + ₹2L) at 5% concessional interest.",
        "financial_limit_display": "₹15,000 toolkit + up to ₹3,00,000 loan at 5% interest",
        "is_loan_scheme": True,
        "is_subsidy_scheme": True,
        "official_application_url": "https://pmvishwakarma.gov.in",
        "official_info_url": "https://pmvishwakarma.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": [
            "Persons who availed loans under PMEGP, PM SVANidhi, or MUDRA in the past 5 years are ineligible.",
            "Government employees and their immediate family members are excluded.",
            "Restricted to one member per family (husband, wife, unmarried children).",
        ],
        "uncertainty_notes": "Only the 18 notified traditional trades are eligible.",
        "faqs": [
            {"q": "What is the loan interest rate?", "a": "Beneficiaries pay a concessional 5% interest rate, with Government of India providing up to 8% interest subvention."},
        ],
        "translations": {
            "hi": {"short_name": "पीएम विश्वकर्मा योजना", "short_description": "18 पारंपरिक कारीगर व्यवसायों के लिए ₹15,000 टूलकिट और 5% ब्याज पर ₹3 लाख तक ऋण।"},
            "mr": {"short_name": "पीएम विश्वकर्मा योजना", "short_description": "18 पारंपारिक कारागीर व्यवसायांसाठी ₹15,000 टूलकिट आणि 5% व्याजदराने ₹3 लाखांपर्यंत कर्ज."},
        },
        "sources": [
            {
                "source_title": "PM Vishwakarma Official Portal",
                "source_url": "https://pmvishwakarma.gov.in",
                "authority": "Ministry of MSME",
                "supported_fields": ["eligibility_rules", "benefits", "exclusions"],
                "excerpt": "Age 18+, 18 trades, ₹15,000 toolkit e-voucher, ₹1L + ₹2L credit at 5% concessional rate.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Applicant must be at least 18 years old at registration.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "artisan_occupation", "attribute_name": "enterprise_type", "operator": "in", "expected_value": ["artisan", "service"], "description": "Must be self-employed in one of the 18 notified traditional trades.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Aadhaar-linked Mobile Number (for CSC biometric verification)", "category": "identity", "is_mandatory": True, "notes": "Registration takes place via Common Service Centres (CSCs).", "is_sensitive_identifier": True},
            {"document_name": "Bank Account Details (Aadhaar-seeded)", "category": "income", "is_mandatory": True, "notes": "Required for toolkit e-voucher and loan disbursement.", "is_sensitive_identifier": True},
            {"document_name": "Ration Card / Family Details", "category": "address", "is_mandatory": True, "notes": "Used to verify one-per-family eligibility rule."},
        ],
        "benefits": [
            {"title": "Toolkit Incentive", "benefit_type": "subsidy", "amount_or_limit": "Up to ₹15,000 via e-voucher", "details": "Provided at the start of Basic Skill Training.", "is_verified": True},
            {"title": "Enterprise Development Loan", "benefit_type": "loan", "amount_or_limit": "Up to ₹3,00,000 (₹1L + ₹2L)", "details": "Fixed 5% concessional interest rate for beneficiaries.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Visit Nearest CSC with Aadhaar", "description": "Artisans register through CSCs with Aadhaar biometric authentication on pmvishwakarma.gov.in.", "portal_url": "https://pmvishwakarma.gov.in"},
            {"step_number": 2, "title": "Three-Stage Verification", "description": "Gram Panchayat / ULB, District Committee, and Screening Committee verify eligibility.", "portal_url": "https://pmvishwakarma.gov.in"},
            {"step_number": 3, "title": "Skill Training & Credit Support", "description": "Complete basic training to unlock toolkit voucher and 1st tranche loan.", "portal_url": "https://pmvishwakarma.gov.in"},
        ],
    },
    {
        "slug": "stand-up-india",
        "official_name": "Stand-Up India Scheme",
        "short_name": "Stand-Up India",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Department of Financial Services, Ministry of Finance",
        "short_description": "Bank loans from ₹10 lakh to ₹1 crore for greenfield enterprises led by SC, ST, or Women entrepreneurs (extended up to March 31, 2031).",
        "detailed_description": (
            "Stand-Up India facilitates composite bank loans between ₹10 lakh and ₹1 crore to at least one SC/ST borrower "
            "and at least one woman borrower per scheduled commercial bank branch for setting up a greenfield enterprise."
        ),
        "intended_beneficiaries": ["Women entrepreneurs", "SC entrepreneurs", "ST entrepreneurs"],
        "benefit_summary": "Composite bank loans (term + working capital) between ₹10 lakh and ₹1 crore for first-time greenfield ventures.",
        "financial_limit_display": "₹10,00,000 to ₹1,00,00,000",
        "is_loan_scheme": True,
        "is_subsidy_scheme": False,
        "official_application_url": "https://www.standupmitra.in",
        "official_info_url": "https://www.myscheme.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": [
            "Only greenfield (first-time) ventures in manufacturing, services, trading, or allied agriculture qualify.",
            "For non-individual entities, at least 51% shareholding and controlling stake must be held by an SC/ST or woman entrepreneur.",
        ],
        "uncertainty_notes": "Loan interest rates and margin money requirements follow individual bank/RBI guidelines.",
        "faqs": [
            {"q": "Is Stand-Up India currently active?", "a": "Yes, the Union Cabinet approved continuation of Stand-Up India up to March 31, 2031."},
        ],
        "translations": {
            "hi": {"short_name": "स्टैंड-अप इंडिया योजना", "short_description": "महिला, अनुसूचित जाति और जनजाति उद्यमियों के लिए ₹10 लाख से ₹1 करोड़ तक ग्रीनफील्ड उद्यम ऋण।"},
            "mr": {"short_name": "स्टँड-अप इंडिया योजना", "short_description": "महिला, अनुसूचित जाती व जमाती उद्योजकांसाठी ₹10 लाख ते ₹1 कोटीपर्यंत ग्रीनफील्ड व्यवसाय कर्ज."},
        },
        "sources": [
            {
                "source_title": "Stand-Up Mitra Official Portal",
                "source_url": "https://www.standupmitra.in",
                "authority": "Department of Financial Services / SIDBI",
                "supported_fields": ["financial_limit_display", "eligibility_rules", "official_application_url"],
                "excerpt": "Composite loans ₹10 lakh to ₹1 crore for greenfield ventures by SC, ST, or Women entrepreneurs.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Applicant must be at least 18 years old.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "business_flag", "attribute_name": "owns_business", "operator": "equals", "expected_value": True, "description": "Must be setting up a greenfield enterprise.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Caste Certificate (for SC/ST applicants) or Identity Proof (for Women entrepreneurs)", "category": "identity", "is_mandatory": True, "notes": "Verifies SC/ST/Women eligibility."},
            {"document_name": "Greenfield Project Report & Incorporation/Ownership Proof", "category": "business", "is_mandatory": True, "notes": "51%+ controlling stake proof if non-individual."},
        ],
        "benefits": [
            {"title": "Composite Bank Loan", "benefit_type": "loan", "amount_or_limit": "₹10 lakh to ₹1 crore", "details": "Covers both term loan and working capital for greenfield enterprises.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register on Stand-Up Mitra or JanSamarth", "description": "Select handholding agency or apply directly to a scheduled commercial bank branch.", "portal_url": "https://www.standupmitra.in"},
        ],
    },
    {
        "slug": "udyam-registration",
        "official_name": "Udyam Registration (MSME Registration)",
        "short_name": "Udyam Registration",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Micro, Small and Medium Enterprises (MoMSME)",
        "short_description": "100% free, paperless official registration for Micro, Small, and Medium Enterprises with permanent Udyam Registration Number.",
        "detailed_description": (
            "Udyam Registration is the single official MSME registration portal of the Government of India. "
            "Registration is completely free, requires no renewal, and classifies enterprises as Micro, Small, or Medium "
            "based on investment and annual turnover."
        ),
        "intended_beneficiaries": ["Micro enterprises", "Small businesses", "Medium enterprises", "Self-employed proprietors"],
        "benefit_summary": "Free official MSME recognition certificate with QR code, unlocking priority sector lending and MSME scheme access.",
        "financial_limit_display": "Micro: ≤₹2.5 Cr inv / ≤₹10 Cr turnover; Small: ≤₹25 Cr / ≤₹100 Cr",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://udyamregistration.gov.in",
        "official_info_url": "https://udyamregistration.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": [
            "Never pay any fee to private websites claiming to process Udyam Registration — the official portal is 100% free.",
        ],
        "uncertainty_notes": "Udyam is a registration prerequisite rather than a direct cash grant.",
        "faqs": [
            {"q": "Is there a government fee for Udyam Registration?", "a": "No. Official Udyam Registration on udyamregistration.gov.in is completely free."},
        ],
        "translations": {
            "hi": {"short_name": "उद्यम पंजीकरण (MSME)", "short_description": "सूक्ष्म, लघु और मध्यम उद्यमों के लिए 100% निःशुल्क और पेपरलेस सरकारी पंजीकरण।"},
            "mr": {"short_name": "उद्यम नोंदणी (MSME)", "short_description": "सूक्ष्म, लघु आणि मध्यम उद्योगांसाठी 100% मोफत व कागदविरहित अधिकृत नोंदणी."},
        },
        "sources": [
            {
                "source_title": "Udyam Registration Official Portal",
                "source_url": "https://udyamregistration.gov.in",
                "authority": "Ministry of MSME",
                "supported_fields": ["short_description", "financial_limit_display", "official_application_url"],
                "excerpt": "Completely free, paperless MSME registration based on self-declaration; no renewal required.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "owns_enterprise", "attribute_name": "owns_business", "operator": "equals", "expected_value": True, "description": "Applicant operates a Micro, Small, or Medium enterprise.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Entrepreneur Aadhaar & PAN Details (entered only on official udyamregistration.gov.in)", "category": "identity", "is_mandatory": True, "notes": "Do not share on third-party portals.", "is_sensitive_identifier": True},
            {"document_name": "Enterprise Bank Account & NIC Activity Code", "category": "business", "is_mandatory": True, "notes": "Self-declared during online registration."},
        ],
        "benefits": [
            {"title": "Permanent Udyam Certificate", "benefit_type": "registration", "amount_or_limit": "₹0 Official Fee (Free)", "details": "Dynamic QR-coded digital certificate valid without renewal.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Visit udyamregistration.gov.in", "description": "Verify exact .gov.in domain before entering Aadhaar/OTP.", "portal_url": "https://udyamregistration.gov.in"},
            {"step_number": 2, "title": "Self-Declare Enterprise Details", "description": "Enter business activity, investment, and bank account details to download certificate.", "portal_url": "https://udyamregistration.gov.in"},
        ],
    },
    {
        "slug": "pm-svanidhi",
        "official_name": "PM Street Vendor's AtmaNirbhar Nidhi (PM SVANidhi)",
        "short_name": "PM SVANidhi",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Housing and Urban Affairs (MoHUA)",
        "short_description": "Collateral-free working capital micro-loans (₹10,000 → ₹20,000 → ₹50,000) with 7% interest subsidy for urban street vendors.",
        "detailed_description": (
            "PM SVANidhi provides progressive working capital loans to street vendors in urban and surrounding peri-urban areas "
            "who hold a Certificate of Vending, are ULB-surveyed, or obtain a Letter of Recommendation."
        ),
        "intended_beneficiaries": ["Urban street vendors", "Hawkers & cart vendors"],
        "benefit_summary": "Progressive collateral-free loans: ₹10,000 (1st), ₹20,000 (2nd), ₹50,000 (3rd), plus 7% p.a. interest subsidy on timely repayment.",
        "financial_limit_display": "₹10,000 / ₹20,000 / ₹50,000 tranches + 7% interest subsidy",
        "is_loan_scheme": True,
        "is_subsidy_scheme": True,
        "official_application_url": "https://pmsvanidhi.mohua.gov.in",
        "official_info_url": "https://pmsvanidhi.mohua.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Applicable only to eligible urban/peri-urban street vendors verified by ULB/TVC."],
        "uncertainty_notes": "Requires Certificate of Vending or Letter of Recommendation from Town Vending Committee / ULB.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम स्वनिधि योजना", "short_description": "शहरी रेहड़ी-पटरी विक्रेताओं के लिए ₹10,000 से ₹50,000 तक बिना गारंटी कार्यशील पूंजी ऋण।"},
            "mr": {"short_name": "पीएम स्वनिधी योजना", "short_description": "शहरी पथारी व फेरीवाल्यांसाठी ₹10,000 ते ₹50,000 पर्यंत तारणमुक्त खेळते भांडवल कर्ज."},
        },
        "sources": [
            {
                "source_title": "PM SVANidhi Official Portal",
                "source_url": "https://pmsvanidhi.mohua.gov.in",
                "authority": "Ministry of Housing and Urban Affairs",
                "supported_fields": ["financial_limit_display", "eligibility_rules", "benefits"],
                "excerpt": "Progressive ₹10k/₹20k/₹50k working capital loans with 7% interest subsidy for street vendors.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "urban_area", "attribute_name": "residence_type", "operator": "equals", "expected_value": "urban", "description": "Vendor must operate within urban/peri-urban ULB limits.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Adult street vendor (18+).", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Certificate of Vending / ULB ID Card / Letter of Recommendation", "category": "business", "is_mandatory": True, "notes": "Issued by Urban Local Body / Town Vending Committee."},
            {"document_name": "Identity Proof & Active Bank Account", "category": "identity", "is_mandatory": True, "notes": "Needed for DBT subsidy and digital QR onboarding.", "is_sensitive_identifier": True},
        ],
        "benefits": [
            {"title": "Working Capital Tranches", "benefit_type": "loan", "amount_or_limit": "₹10,000 / ₹20,000 / ₹50,000", "details": "7% p.a. interest subsidy on timely repayment plus digital cashback.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Verify Vendor Status / Obtain LoR", "description": "Confirm ULB survey listing or request a Letter of Recommendation on pmsvanidhi.mohua.gov.in.", "portal_url": "https://pmsvanidhi.mohua.gov.in"},
        ],
    },
    {
        "slug": "national-scholarship-portal",
        "official_name": "National Scholarship Portal (NSP) — Central & UGC Scholarships",
        "short_name": "National Scholarship Portal (NSP)",
        "category_slug": "education-scholarships",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Electronics & IT / Respective Central Ministries, Government of India",
        "short_description": "Single official gateway for Pre-Matric, Post-Matric, and Merit-cum-Means scholarships via 14-digit One Time Registration (OTR).",
        "detailed_description": (
            "The National Scholarship Portal (scholarships.gov.in) unifies central, UGC, AICTE, and state scholarship schemes. "
            "Students complete free One Time Registration (OTR) to receive a permanent 14-digit ID and apply for eligible scholarships."
        ),
        "intended_beneficiaries": ["School students", "College & university students", "Technical & professional students"],
        "benefit_summary": "Centralized free scholarship discovery and Direct Benefit Transfer (DBT) disbursement across multiple ministry schemes.",
        "financial_limit_display": "Varies by specific scheme on scholarships.gov.in",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://scholarships.gov.in",
        "official_info_url": "https://scholarships.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": [
            "Generating an OTR ID alone does not submit a scholarship application — a scheme-specific form must be submitted.",
            "Individual ministry schemes enforce their own family income and qualifying marks thresholds.",
        ],
        "uncertainty_notes": "Exact scholarship rupee amounts depend on the individual Central/UGC/State scheme selected inside NSP.",
        "faqs": [
            {"q": "Is there any fee for NSP OTR registration?", "a": "OTR registration directly on scholarships.gov.in is free of cost."},
        ],
        "translations": {
            "hi": {"short_name": "राष्ट्रीय छात्रवृत्ति पोर्टल (NSP)", "short_description": "प्री-मैट्रिक, पोस्ट-मैट्रिक और मेरिट-कम-मीन्स छात्रवृत्ति के लिए आधिकारिक 14-अंकीय OTR पोर्टल।"},
            "mr": {"short_name": "राष्ट्रीय शिष्यवृत्ती पोर्टल (NSP)", "short_description": "पूर्व-मॅट्रिक, मॅट्रिकोत्तर आणि गुणवत्ता-सह-साधन शिष्यवृत्तीसाठी अधिकृत 14-अंकी OTR पोर्टल."},
        },
        "sources": [
            {
                "source_title": "National Scholarship Portal Official Guidelines",
                "source_url": "https://scholarships.gov.in",
                "authority": "Government of India",
                "supported_fields": ["eligibility_rules", "required_documents", "application_steps"],
                "excerpt": "14-digit OTR via Aadhaar Face Authentication; full-time recognized institutional enrollment required.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "student_status", "attribute_name": "is_student", "operator": "equals", "expected_value": True, "description": "Applicant must be enrolled as a full-time student in a recognized institution.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Institution Enrollment / Student ID & Previous Marksheets", "category": "education", "is_mandatory": True, "notes": "Verified by school/college nodal officer."},
            {"document_name": "Family Income Certificate (Competent Authority)", "category": "income", "is_mandatory": True, "notes": "Required for means-based scholarships."},
            {"document_name": "NPCI-seeded Bank Account Details", "category": "income", "is_mandatory": True, "notes": "For Direct Benefit Transfer (DBT).", "is_sensitive_identifier": True},
            {"document_name": "Caste / Domicile / UDID Certificate (as applicable)", "category": "identity", "is_mandatory": False, "notes": "Required for reserved/disability schemes."},
        ],
        "benefits": [
            {"title": "Direct Benefit Transfer Scholarship", "benefit_type": "scholarship", "amount_or_limit": "Scheme-specific (see NSP)", "details": "Credited directly to student's NPCI-mapped bank account.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Complete 14-Digit OTR", "description": "Register mobile and complete Face Auth on the NSP OTR app.", "portal_url": "https://scholarships.gov.in"},
            {"step_number": 2, "title": "Submit Scheme Application", "description": "Log in with OTR on scholarships.gov.in, upload required certificates, and submit before deadline.", "portal_url": "https://scholarships.gov.in"},
        ],
    },
    {
        "slug": "mahadbt-maharashtra-scholarships",
        "official_name": "MahaDBT 2.0 — Maharashtra Post-Matric Scholarship & Freeship Portal",
        "short_name": "MahaDBT Scholarships",
        "category_slug": "education-scholarships",
        "jurisdiction": "state",
        "state_name": "Maharashtra",
        "responsible_authority": "Government of Maharashtra (Social Justice, DHE, DTE, Tribal, OBC/VJNT Departments)",
        "short_description": "Official Maharashtra Direct Benefit Transfer scholarship umbrella portal covering EBC, OBC, SC, ST, VJNT, and Minority students.",
        "detailed_description": (
            "MahaDBT 2.0 (mahadbt2.maharashtra.gov.in) hosts post-matric scholarships, tuition fee reimbursements (freeships), "
            "and hostel maintenance allowances across Maharashtra departments including Rajarshi Chhatrapati Shahu Maharaj EBC scholarship."
        ),
        "intended_beneficiaries": ["Maharashtra domiciled students", "Post-matric, diploma, UG, PG & technical students"],
        "benefit_summary": "Tuition fee reimbursement, exam fee waivers, and maintenance allowances under state department schemes.",
        "financial_limit_display": "Varies by department & category (income cap often up to ₹8 lakh for EBC)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://mahadbt2.maharashtra.gov.in",
        "official_info_url": "https://mahadbt.maharashtra.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Applicant must generally hold Maharashtra domicile and pursue approved post-matric courses."],
        "uncertainty_notes": "Exact income ceilings and fee reimbursement percentages depend on the specific department GR.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "महाडीबीटी छात्रवृत्ति (महाराष्ट्र)", "short_description": "महाराष्ट्र के पोस्ट-मैट्रिक छात्रों के लिए ट्यूशन फीस और छात्रवृत्ति हेतु आधिकारिक डीबीटी पोर्टल।"},
            "mr": {"short_name": "महाडीबीटी शिष्यवृत्ती योजना", "short_description": "महाराष्ट्रातील मॅट्रिकोत्तर विद्यार्थ्यांसाठी शिक्षण शुल्क प्रतिपूर्ती आणि शिष्यवृत्तीचे अधिकृत पोर्टल."},
        },
        "sources": [
            {
                "source_title": "MahaDBT 2.0 Official Maharashtra Portal",
                "source_url": "https://mahadbt2.maharashtra.gov.in",
                "authority": "Government of Maharashtra",
                "supported_fields": ["eligibility_rules", "official_application_url", "short_description"],
                "excerpt": "Unified DBT portal for Maharashtra Social Justice, DHE, DTE, Tribal, and OBC/VJNT post-matric schemes.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "student_flag", "attribute_name": "is_student", "operator": "equals", "expected_value": True, "description": "Applicant must be a student enrolled in an approved post-matric course.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "mh_domicile", "attribute_name": "state", "operator": "equals", "expected_value": "Maharashtra", "description": "Applicant must be domiciled in Maharashtra.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "income_cap_8l", "attribute_name": "annual_income_inr", "operator": "less_than_or_equal", "expected_value": 800000, "description": "Annual family income threshold (up to ₹8,00,000 for EBC/common schemes; varies by category).", "is_mandatory": False, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Maharashtra Domicile Certificate", "category": "address", "is_mandatory": True, "notes": "Mandatory for state schemes."},
            {"document_name": "Tehsildar Income Certificate", "category": "income", "is_mandatory": True, "notes": "Shows annual family income."},
            {"document_name": "CAP Allotment Letter / Bonafide & Fee Receipt", "category": "education", "is_mandatory": True, "notes": "Proof of current course admission."},
            {"document_name": "Caste & Caste Validity Certificate (if applicable)", "category": "identity", "is_mandatory": False, "notes": "Required for SC/ST/OBC/VJNT schemes."},
        ],
        "benefits": [
            {"title": "Tuition & Exam Fee Reimbursement / Maintenance", "benefit_type": "scholarship", "amount_or_limit": "Scheme-specific via MahaDBT", "details": "Transferred directly to student's Aadhaar-linked bank account and/or institute.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register on mahadbt2.maharashtra.gov.in", "description": "Complete profile and use 'Find Eligible Schemes' inside MahaDBT.", "portal_url": "https://mahadbt2.maharashtra.gov.in"},
        ],
    },
    {
        "slug": "pm-kisan",
        "official_name": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
        "short_name": "PM-KISAN",
        "category_slug": "agriculture-farmers",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Department of Agriculture and Farmers Welfare, Ministry of Agriculture",
        "short_description": "Direct income support of ₹6,000 per year (three ₹2,000 installments) to eligible landholding farmer families.",
        "detailed_description": (
            "PM-KISAN transfers ₹6,000 annually in three equal four-monthly installments of ₹2,000 directly into Aadhaar-seeded "
            "bank accounts of eligible landholding farmer families (defined as husband, wife, and minor children)."
        ),
        "intended_beneficiaries": ["Landholding farmer families"],
        "benefit_summary": "₹6,000 per year in three installments of ₹2,000 directly via DBT.",
        "financial_limit_display": "₹6,000 / year (₹2,000 x 3 installments)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://pmkisan.gov.in",
        "official_info_url": "https://pmkisan.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": [
            "Institutional landholders are excluded.",
            "Income tax payers in the last assessment year are excluded.",
            "Serving/retired government & PSU officers/employees (excluding Class IV / MTS) and pensioners drawing ≥₹10,000/month are excluded.",
            "Registered practicing doctors, engineers, lawyers, CAs, and architects are excluded.",
        ],
        "uncertainty_notes": "Mandatory eKYC, Aadhaar bank seeding, and state land-record seeding are required for disbursement.",
        "faqs": [
            {"q": "How is a farmer family defined under PM-KISAN?", "a": "Husband, wife, and minor children owning cultivable land per State/UT land records."},
        ],
        "translations": {
            "hi": {"short_name": "पीएम-किसान सम्मान निधि", "short_description": "पात्र भूमिधारक किसान परिवारों को ₹6,000 प्रति वर्ष (₹2,000 की तीन किस्तें) सीधी आय सहायता।"},
            "mr": {"short_name": "पीएम-किसान सन्मान निधी", "short_description": "पात्र जमीनधारक शेतकरी कुटुंबांना दरवर्षी ₹6,000 (₹2,000 चे तीन हप्ते) थेट आर्थिक मदत."},
        },
        "sources": [
            {
                "source_title": "PM-KISAN Official Portal",
                "source_url": "https://pmkisan.gov.in",
                "authority": "Ministry of Agriculture & Farmers Welfare",
                "supported_fields": ["benefits", "eligibility_rules", "exclusions"],
                "excerpt": "₹6,000/year in 3 equal installments of ₹2,000; excludes taxpayers, institutional holders, and ₹10,000+ govt pensioners.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "is_farmer_flag", "attribute_name": "is_farmer", "operator": "equals", "expected_value": True, "description": "Applicant must belong to a farmer family.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "landholding_flag", "attribute_name": "has_landholding", "operator": "equals", "expected_value": True, "description": "Family must own cultivable land as per State/UT land records.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "non_taxpayer", "attribute_name": "is_taxpayer", "operator": "equals", "expected_value": False, "description": "Family members must not have paid income tax in the last assessment year.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Cultivable Landholding Record (7/12 Extract / Khatauni)", "category": "agriculture", "is_mandatory": True, "notes": "Must match State/UT land records."},
            {"document_name": "NPCI/Aadhaar-seeded Bank Account & eKYC", "category": "income", "is_mandatory": True, "notes": "eKYC is mandatory on pmkisan.gov.in.", "is_sensitive_identifier": True},
        ],
        "benefits": [
            {"title": "Annual Farmer Income Support", "benefit_type": "direct_transfer", "amount_or_limit": "₹6,000 per year", "details": "Paid in 3 equal ₹2,000 installments every 4 months.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "New Farmer Registration & eKYC", "description": "Apply under Farmers Corner on pmkisan.gov.in or via CSC and complete eKYC.", "portal_url": "https://pmkisan.gov.in"},
        ],
    },
    {
        "slug": "kisan-credit-card",
        "official_name": "Kisan Credit Card (KCC) & Modified Interest Subvention Scheme",
        "short_name": "Kisan Credit Card (KCC)",
        "category_slug": "agriculture-farmers",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Agriculture / Department of Financial Services",
        "short_description": "Low-cost institutional crop & allied-activity credit (7% standard, effectively 4% p.a. with prompt repayment incentive).",
        "detailed_description": (
            "KCC provides timely short-term crop loans and working capital to owner-cultivators, tenant farmers, sharecroppers, "
            "SHGs/JLGs, and animal husbandry, dairy, poultry, and fisheries farmers."
        ),
        "intended_beneficiaries": ["Owner-cultivators", "Tenant farmers & sharecroppers", "Dairy, poultry & fisheries farmers"],
        "benefit_summary": "Short-term crop loans up to ₹3 lakh at 7% p.a., reduced to an effective 4% p.a. with 3% Prompt Repayment Incentive.",
        "financial_limit_display": "Up to ₹3,00,000 standard limit (4% effective interest on prompt repayment)",
        "is_loan_scheme": True,
        "is_subsidy_scheme": True,
        "official_application_url": "https://www.jansamarth.in",
        "official_info_url": "https://www.myscheme.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Loan limit and collateral waiver thresholds follow RBI/banking guidelines."],
        "uncertainty_notes": "Collateral-free limit is typically up to ₹2 lakh per RBI guidelines; higher limits depend on bank tie-ups.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "किसान क्रेडिट कार्ड (KCC)", "short_description": "किसानों के लिए सस्ता फसल ऋण (समय पर चुकाने पर प्रभावी 4% वार्षिक ब्याज दर)।"},
            "mr": {"short_name": "किसान क्रेडिट कार्ड (KCC)", "short_description": "शेतकरी व पशुपालकांसाठी स्वस्त पीक कर्ज (वेळेवर परतफेडीवर प्रभावी 4% वार्षिक व्याजदर)."},
        },
        "sources": [
            {
                "source_title": "JanSamarth & Fasal Rin / myScheme KCC Guidelines",
                "source_url": "https://www.jansamarth.in",
                "authority": "Government of India",
                "supported_fields": ["financial_limit_display", "eligibility_rules", "benefits"],
                "excerpt": "7% crop loan with 3% prompt repayment incentive yielding 4% effective interest rate.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "farmer_role", "attribute_name": "is_farmer", "operator": "equals", "expected_value": True, "description": "Applicant must be engaged in cultivation, sharecropping, dairy, poultry, or fisheries.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Land Ownership / Tenancy / Allied Activity Proof", "category": "agriculture", "is_mandatory": True, "notes": "7/12 extract, lease agreement, or dairy/fisheries proof."},
            {"document_name": "Identity & Address Proof", "category": "identity", "is_mandatory": True, "notes": "For bank KYC."},
        ],
        "benefits": [
            {"title": "Subsidized Agricultural Credit", "benefit_type": "loan", "amount_or_limit": "7% p.a. (4% effective with PRI)", "details": "3% Prompt Repayment Incentive for timely repayment of short-term loans.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Apply via JanSamarth or Bank Branch", "description": "Submit KCC application at Commercial Bank, RRB, Cooperative Bank, or jansamarth.in.", "portal_url": "https://www.jansamarth.in"},
        ],
    },
    {
        "slug": "pm-fasal-bima-yojana",
        "official_name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
        "short_name": "PM Fasal Bima Yojana",
        "category_slug": "agriculture-farmers",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Department of Agriculture and Farmers Welfare, Government of India",
        "short_description": "Voluntary crop insurance with heavily subsidized farmer premiums: 2% (Kharif), 1.5% (Rabi), 5% (Commercial/Horticultural).",
        "detailed_description": (
            "PMFBY protects loanee and non-loanee farmers (including tenant farmers and sharecroppers) growing notified crops in "
            "notified areas against natural calamities, pests, and diseases."
        ),
        "intended_beneficiaries": ["Loanee & non-loanee farmers", "Tenant farmers & sharecroppers"],
        "benefit_summary": "Farmer premium capped at 2% (Kharif), 1.5% (Rabi), and 5% (Commercial/Horticultural); remaining premium subsidized by Government.",
        "financial_limit_display": "Farmer premium: 2% Kharif / 1.5% Rabi / 5% Commercial",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://pmfby.gov.in",
        "official_info_url": "https://pmfby.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Applies only to notified crops in state-notified insurance areas within seasonal cut-off dates."],
        "uncertainty_notes": "Some states operate integrated state crop insurance portals.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम फसल बीमा योजना", "short_description": "खरीफ (2%), रबी (1.5%) और व्यावसायिक फसलों (5%) के लिए सरकारी सब्सिडी वाला फसल बीमा।"},
            "mr": {"short_name": "पीएम पीक विमा योजना", "short_description": "खरीप (2%), रब्बी (1.5%) आणि नगदी पिकांसाठी (5%) अनुदानित पीक विमा संरक्षण."},
        },
        "sources": [
            {
                "source_title": "PMFBY National Crop Insurance Portal",
                "source_url": "https://pmfby.gov.in",
                "authority": "Ministry of Agriculture & Farmers Welfare",
                "supported_fields": ["benefits", "eligibility_rules", "official_application_url"],
                "excerpt": "Voluntary enrollment; farmer premium 2% Kharif, 1.5% Rabi, 5% commercial/horticultural crops.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "farmer_status", "attribute_name": "is_farmer", "operator": "equals", "expected_value": True, "description": "Farmer growing notified crops in notified areas.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Land / Sowing Declaration Record", "category": "agriculture", "is_mandatory": True, "notes": "Specifies crop sown and area."},
            {"document_name": "Bank Passbook & Identity Proof", "category": "identity", "is_mandatory": True, "notes": "For claim payout."},
        ],
        "benefits": [
            {"title": "Subsidized Crop Insurance", "benefit_type": "insurance", "amount_or_limit": "2% Kharif / 1.5% Rabi / 5% Commercial", "details": "No upper cap on central/state premium subsidy.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Enroll Before Seasonal Cut-off", "description": "Apply via pmfby.gov.in, CSC, or financing bank before sowing cut-off date.", "portal_url": "https://pmfby.gov.in"},
        ],
    },
    {
        "slug": "national-career-service",
        "official_name": "National Career Service (NCS)",
        "short_name": "National Career Service",
        "category_slug": "employment-skills",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Labour and Employment, Government of India",
        "short_description": "100% free official job-matching, career counseling, and skill-resource portal for Indian citizens aged 14+.",
        "detailed_description": (
            "NCS (ncs.gov.in) connects job seekers with employers, career counselors, and vocational guidance across India "
            "with zero registration or application fees."
        ),
        "intended_beneficiaries": ["Job seekers", "Freshers & students", "ITI/Diploma holders", "Experienced workers"],
        "benefit_summary": "Free job listings, career counseling, resume building, and employment exchange registration.",
        "financial_limit_display": "100% Free Portal (₹0 fee)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://www.ncs.gov.in",
        "official_info_url": "https://www.ncs.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Government does not charge any registration or placement fee on NCS."],
        "uncertainty_notes": "Job selection depends on individual employer requirements.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "राष्ट्रीय करियर सेवा (NCS)", "short_description": "नौकरी खोजने वालों के लिए 100% निःशुल्क सरकारी रोजगार और करियर परामर्श पोर्टल।"},
            "mr": {"short_name": "राष्ट्रीय करिअर सेवा (NCS)", "short_description": "नोकरी शोधणाऱ्यांसाठी 100% मोफत शासकीय रोजगार आणि करिअर मार्गदर्शन पोर्टल."},
        },
        "sources": [
            {
                "source_title": "National Career Service Official Portal",
                "source_url": "https://www.ncs.gov.in",
                "authority": "Ministry of Labour and Employment",
                "supported_fields": ["eligibility_rules", "benefits", "application_steps"],
                "excerpt": "100% free registration for citizens aged 14+ with no minimum qualification barrier.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_14_plus", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 14, "description": "Minimum age for NCS job-seeker registration is 14 years.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "One Unique ID (Voter ID / Driving License / Passport / UAN / Aadhaar)", "category": "identity", "is_mandatory": True, "notes": "Entered during registration on ncs.gov.in.", "is_sensitive_identifier": True},
            {"document_name": "Education & Skill Certificates (if applicable)", "category": "education", "is_mandatory": False, "notes": "Improves job matching."},
        ],
        "benefits": [
            {"title": "Free Job Matching & Career Counseling", "benefit_type": "training", "amount_or_limit": "₹0 (Free)", "details": "Official job board, job fairs, and career counseling.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register at www.ncs.gov.in", "description": "Select Jobseeker, verify OTP, and build your skills/education profile.", "portal_url": "https://www.ncs.gov.in"},
        ],
    },
    {
        "slug": "pmkvy-skill-india",
        "official_name": "Pradhan Mantri Kaushal Vikas Yojana 4.0 (PMKVY 4.0)",
        "short_name": "PMKVY 4.0 Skill Training",
        "category_slug": "employment-skills",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Skill Development and Entrepreneurship (MSDE)",
        "short_description": "Free industry-aligned skill training and certification for youth aged 15-45 via Skill India Digital Hub.",
        "detailed_description": (
            "PMKVY 4.0 enables school/college dropouts and unemployed youth to enroll in short-term skill training and "
            "Recognition of Prior Learning (RPL) courses through Skill India Digital Hub."
        ),
        "intended_beneficiaries": ["Youth aged 15-45", "Unemployed job seekers", "Dropouts & workers seeking upskilling"],
        "benefit_summary": "Free skill training and NSQF-aligned certification via Skill India Digital Hub.",
        "financial_limit_display": "Free government-sponsored training",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://www.skillindiadigital.gov.in",
        "official_info_url": "https://www.skillindiadigital.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Specific job-role educational prerequisites depend on the chosen sector course."],
        "uncertainty_notes": "Course availability depends on nearby active training centers/batches.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम कौशल विकास योजना 4.0", "short_description": "15-45 वर्ष के युवाओं के लिए स्किल इंडिया डिजिटल पर निःशुल्क कौशल प्रशिक्षण और प्रमाणन।"},
            "mr": {"short_name": "पीएम कौशल विकास योजना 4.0", "short_description": "15-45 वयोगटातील युवकांसाठी स्किल इंडिया डिजिटलद्वारे मोफत कौशल्य प्रशिक्षण व प्रमाणपत्र."},
        },
        "sources": [
            {
                "source_title": "Skill India Digital Hub Official Portal",
                "source_url": "https://www.skillindiadigital.gov.in",
                "authority": "MSDE / NSDC",
                "supported_fields": ["eligibility_rules", "application_steps", "official_application_url"],
                "excerpt": "Targets youth aged 15-45 with Aadhaar e-KYC registration on Skill India Digital Hub.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_min_15", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 15, "description": "Minimum target age 15 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_max_45", "attribute_name": "age", "operator": "less_than_or_equal", "expected_value": 45, "description": "General target age up to 45 years.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Aadhaar-linked Mobile for SIDH e-KYC", "category": "identity", "is_mandatory": True, "notes": "Used on skillindiadigital.gov.in.", "is_sensitive_identifier": True},
            {"document_name": "Prior Education Marksheet (varies by course)", "category": "education", "is_mandatory": False, "notes": "Depends on job role."},
        ],
        "benefits": [
            {"title": "Free Skill Training & Certification", "benefit_type": "training", "amount_or_limit": "Free course enrollment", "details": "NSQF certification upon passing assessment.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register as Learner on SIDH", "description": "Complete e-KYC on skillindiadigital.gov.in and apply to a nearby batch.", "portal_url": "https://www.skillindiadigital.gov.in"},
        ],
    },
    {
        "slug": "naps-apprenticeship",
        "official_name": "National Apprenticeship Promotion Scheme (NAPS-2)",
        "short_name": "NAPS Apprenticeship",
        "category_slug": "employment-skills",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Skill Development and Entrepreneurship (MSDE)",
        "short_description": "On-the-job apprenticeship training with central government DBT stipend support of 25% of prescribed minimum stipend (up to ₹1,500/month).",
        "detailed_description": (
            "NAPS promotes industry apprenticeships for youth (14+ general, 18+ hazardous trades) under an Earn While You Learn model, "
            "with central DBT stipend support up to ₹1,500/month alongside employer stipend."
        ),
        "intended_beneficiaries": ["Youth aged 14+", "5th pass to Graduates / ITI / Diploma holders"],
        "benefit_summary": "Monthly industry stipend plus central DBT support of 25% of minimum prescribed stipend (up to ₹1,500/month).",
        "financial_limit_display": "Govt DBT support up to ₹1,500/month (25% of min stipend)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://www.apprenticeshipindia.gov.in",
        "official_info_url": "https://www.apprenticeshipindia.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Hazardous industries require minimum age 18 years."],
        "uncertainty_notes": "Total stipend depends on trade and establishment.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "राष्ट्रीय शिक्षुता प्रोत्साहन योजना (NAPS)", "short_description": "उद्योग प्रशिक्षण के साथ सरकार द्वारा ₹1,500/माह तक डीबीटी स्टाइपेंड सहायता।"},
            "mr": {"short_name": "राष्ट्रीय शिकाऊ उमेदवारी प्रोत्साहन योजना (NAPS)", "short_description": "औद्योगिक प्रशिक्षणासह शासनाकडून दरमहा ₹1,500 पर्यंत डीबीटी विद्यावेतन सहाय्य."},
        },
        "sources": [
            {
                "source_title": "Apprenticeship India Official Portal",
                "source_url": "https://www.apprenticeshipindia.gov.in",
                "authority": "MSDE",
                "supported_fields": ["eligibility_rules", "benefits", "official_application_url"],
                "excerpt": "Age 14+ (18+ hazardous), 25% min stipend up to ₹1,500/month via DBT.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_14", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 14, "description": "Minimum age 14 years (18 years for hazardous trades).", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Educational / ITI Certificate", "category": "education", "is_mandatory": True, "notes": "Minimum 5th pass for optional trades; ITI/Diploma/Degree for designated trades."},
            {"document_name": "Aadhaar-seeded Bank Account", "category": "income", "is_mandatory": True, "notes": "Required for DBT stipend.", "is_sensitive_identifier": True},
        ],
        "benefits": [
            {"title": "DBT Stipend Support", "benefit_type": "direct_transfer", "amount_or_limit": "25% of min stipend up to ₹1,500/month", "details": "Credited via DBT in addition to employer stipend.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register on apprenticeshipindia.gov.in", "description": "Complete candidate profile and apply to establishment opportunities.", "portal_url": "https://www.apprenticeshipindia.gov.in"},
        ],
    },
    {
        "slug": "ayushman-bharat-pmjay",
        "official_name": "Ayushman Bharat — Pradhan Mantri Jan Arogya Yojana (AB PM-JAY)",
        "short_name": "Ayushman Bharat PM-JAY",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "National Health Authority (NHA), Ministry of Health & Family Welfare",
        "short_description": "Cashless secondary and tertiary hospitalization health cover up to ₹5,00,000 per family per year (plus all senior citizens aged 70+).",
        "detailed_description": (
            "AB PM-JAY provides ₹5 lakh per family per year for cashless treatment at empanelled public and private hospitals across India "
            "for SECC-2011 eligible rural/urban families and all senior citizens aged 70 years and above."
        ),
        "intended_beneficiaries": ["SECC-2011 eligible rural/urban families", "Senior citizens aged 70+"],
        "benefit_summary": "₹5,00,000 per family per year cashless hospitalization cover nationwide.",
        "financial_limit_display": "₹5,00,000 per family / year",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://beneficiary.nha.gov.in",
        "official_info_url": "https://pmjay.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Under-70 households must qualify under SECC-2011 deprivation/occupational criteria or state convergence schemes."],
        "uncertainty_notes": "Exact family inclusion must be checked in the official NHA Beneficiary Portal using Ration Card / Name / Mobile.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "आयुष्मान भारत पीएम-जय", "short_description": "पात्र परिवारों और 70+ वरिष्ठ नागरिकों को प्रति वर्ष ₹5 लाख तक का निःशुल्क कैशलेस अस्पताल उपचार।"},
            "mr": {"short_name": "आयुष्मान भारत पीएम-जय", "short_description": "पात्र कुटुंबे आणि 70+ ज्येष्ठ नागरिकांसाठी दरवर्षी ₹5 लाखांपर्यंत कॅशलेस रुग्णालय उपचार."},
        },
        "sources": [
            {
                "source_title": "National Health Authority — PM-JAY Portal",
                "source_url": "https://pmjay.gov.in",
                "authority": "National Health Authority",
                "supported_fields": ["benefits", "eligibility_rules", "official_application_url"],
                "excerpt": "₹5 lakh/year cashless cover; SECC-2011 rural/urban categories and all seniors 70+.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "senior_70_auto", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 70, "description": "All senior citizens aged 70+ are eligible regardless of income; otherwise SECC-2011 criteria must be verified on NHA portal.", "is_mandatory": False, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Ration Card / SECC Family ID & Identity Proof", "category": "identity", "is_mandatory": True, "notes": "Verify listing on beneficiary.nha.gov.in."},
        ],
        "benefits": [
            {"title": "Hospitalization Health Cover", "benefit_type": "insurance", "amount_or_limit": "₹5,00,000 per family/year", "details": "Cashless & portable across empanelled hospitals nationwide.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Check Eligibility on beneficiary.nha.gov.in", "description": "Search by state, district, and name or ration card number.", "portal_url": "https://beneficiary.nha.gov.in"},
        ],
    },
    {
        "slug": "atal-pension-yojana",
        "official_name": "Atal Pension Yojana (APY)",
        "short_name": "Atal Pension Yojana",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "PFRDA / Department of Financial Services, Ministry of Finance",
        "short_description": "Guaranteed minimum monthly pension of ₹1,000 to ₹5,000 from age 60 for non-taxpayer citizens aged 18 to 40.",
        "detailed_description": (
            "APY provides defined minimum guaranteed monthly pension (₹1,000, ₹2,000, ₹3,000, ₹4,000, or ₹5,000) starting at age 60 "
            "with spouse life pension and return of corpus to nominee."
        ),
        "intended_beneficiaries": ["Unorganized sector workers aged 18-40", "Non-income-taxpayers"],
        "benefit_summary": "Guaranteed monthly pension of ₹1,000 to ₹5,000 after age 60.",
        "financial_limit_display": "₹1,000 to ₹5,000 monthly pension at age 60",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://www.jansuraksha.gov.in",
        "official_info_url": "https://financialservices.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Income tax payers are not eligible to join Atal Pension Yojana."],
        "uncertainty_notes": "Monthly contribution varies by entry age and chosen pension slab.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "अटल पेंशन योजना (APY)", "short_description": "18-40 वर्ष के गैर-करदाताओं के लिए 60 वर्ष की आयु के बाद ₹1,000 से ₹5,000 मासिक गारंटीड पेंशन।"},
            "mr": {"short_name": "अटल पेन्शन योजना (APY)", "short_description": "18-40 वयोगटातील बिगर-करदात्यांसाठी वयाच्या 60 नंतर ₹1,000 ते ₹5,000 मासिक हमी पेन्शन."},
        },
        "sources": [
            {
                "source_title": "Department of Financial Services — APY Guidelines",
                "source_url": "https://financialservices.gov.in",
                "authority": "Ministry of Finance / PFRDA",
                "supported_fields": ["eligibility_rules", "benefits", "exclusions"],
                "excerpt": "Age 18-40, bank/post office savings account, non-taxpayers, ₹1,000-₹5,000 pension at 60.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_min_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Entry age must be at least 18 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_max_40", "attribute_name": "age", "operator": "less_than_or_equal", "expected_value": 40, "description": "Entry age must be at most 40 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "non_taxpayer", "attribute_name": "is_taxpayer", "operator": "equals", "expected_value": False, "description": "Income tax payers are not eligible to enroll.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Active Savings Bank or Post Office Account", "category": "income", "is_mandatory": True, "notes": "Used for auto-debit contributions."},
            {"document_name": "Identity Proof & Nominee Details", "category": "identity", "is_mandatory": True, "notes": "Submitted at bank branch or netbanking."},
        ],
        "benefits": [
            {"title": "Guaranteed Monthly Pension", "benefit_type": "pension", "amount_or_limit": "₹1,000 to ₹5,000/month", "details": "Same pension to spouse after subscriber's death, corpus returned to nominee.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Enroll Through Your Bank", "description": "Submit APY registration form at your bank branch or via bank mobile app.", "portal_url": "https://www.jansuraksha.gov.in"},
        ],
    },
    {
        "slug": "pmay-urban-2",
        "official_name": "Pradhan Mantri Awas Yojana – Urban 2.0 (PMAY-U 2.0)",
        "short_name": "PMAY-Urban 2.0",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Housing and Urban Affairs (MoHUA)",
        "short_description": "Urban housing assistance up to ₹2.50 lakh per unit for EWS (≤₹3L), LIG (≤₹6L), and MIG (≤₹9L) families without a pucca house.",
        "detailed_description": (
            "PMAY-U 2.0 supports urban poor and middle-class families who do not own a pucca house anywhere in India "
            "across four verticals: BLC, AHP, ARH, and Interest Subsidy Scheme (ISS)."
        ),
        "intended_beneficiaries": ["Urban EWS/LIG/MIG households without a pucca house"],
        "benefit_summary": "Financial assistance up to ₹2.50 lakh per unit (or interest subsidy under ISS) for eligible urban families.",
        "financial_limit_display": "Up to ₹2,50,000 assistance (EWS ≤₹3L, LIG ≤₹6L, MIG ≤₹9L)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://pmaymis.gov.in",
        "official_info_url": "https://pmaymis.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Family must not own a pucca house anywhere in India."],
        "uncertainty_notes": "Vertical eligibility (BLC vs AHP vs ISS) varies by EWS/LIG/MIG income slab.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम आवास योजना - शहरी 2.0", "short_description": "बिना पक्के मकान वाले शहरी EWS/LIG/MIG परिवारों को ₹2.50 लाख तक आवास सहायता।"},
            "mr": {"short_name": "पीएम आवास योजना - शहरी 2.0", "short_description": "पक्के घर नसलेल्या शहरी EWS/LIG/MIG कुटुंबांसाठी ₹2.50 लाखांपर्यंत घरकुल सहाय्य."},
        },
        "sources": [
            {
                "source_title": "MoHUA PMAY-U 2.0 Official Portal",
                "source_url": "https://pmaymis.gov.in",
                "authority": "Ministry of Housing and Urban Affairs",
                "supported_fields": ["eligibility_rules", "benefits", "official_application_url"],
                "excerpt": "EWS ≤₹3L, LIG ≤₹6L, MIG ≤₹9L; no pucca house; up to ₹2.50 lakh assistance.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "urban_residence", "attribute_name": "residence_type", "operator": "equals", "expected_value": "urban", "description": "Applicant family must reside in an eligible urban area.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "income_mig_cap", "attribute_name": "annual_income_inr", "operator": "less_than_or_equal", "expected_value": 900000, "description": "Annual family income up to ₹9,00,000 (EWS ≤₹3L, LIG ≤₹6L, MIG ≤₹9L).", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Family Income Certificate", "category": "income", "is_mandatory": True, "notes": "Must verify EWS/LIG/MIG bracket."},
            {"document_name": "Self-declaration of No Pucca House & Land/Property Papers (for BLC)", "category": "address", "is_mandatory": True, "notes": "Required during ULB verification."},
        ],
        "benefits": [
            {"title": "Urban Housing Assistance", "benefit_type": "subsidy", "amount_or_limit": "Up to ₹2,50,000 per unit", "details": "Delivered via BLC, AHP, ARH, or ISS verticals.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Apply Online on pmaymis.gov.in", "description": "Select PMAY-U 2.0 vertical and submit details for ULB verification.", "portal_url": "https://pmaymis.gov.in"},
        ],
    },
    {
        "slug": "state-innovation-grant-example",
        "official_name": "Regional MSME Digital Adoption Micro-Grant (Example Unverified Record)",
        "short_name": "Regional MSME Grant (Unverified Example)",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "state",
        "state_name": "Maharashtra",
        "responsible_authority": "Pending Official Source Confirmation",
        "short_description": "Example placeholder record demonstrating how JanSeva AI flags unverified entries and excludes them from definitive eligibility.",
        "detailed_description": (
            "This record is explicitly marked UNVERIFIED to demonstrate source verification governance. "
            "Citizens must confirm current scheme availability, financial limits, and rules directly on official government portals."
        ),
        "intended_beneficiaries": ["Micro-enterprises (Unverified)"],
        "benefit_summary": "Financial limit unknown / unverified — confirm via official state Industries portal.",
        "financial_limit_display": "Unknown (Unverified)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://www.myscheme.gov.in",
        "official_info_url": "https://www.myscheme.gov.in",
        "verification_status": "UNVERIFIED",
        "exclusions": ["Not verified against an active official Government Resolution."],
        "uncertainty_notes": "Unverified example record. Excluded from definitive eligibility determinations until an administrator verifies an official source.",
        "faqs": [],
        "translations": {},
        "sources": [
            {
                "source_title": "Pending Official Confirmation — myScheme Directory Reference",
                "source_url": "https://www.myscheme.gov.in",
                "authority": "Requires Official Verification",
                "supported_fields": [],
                "excerpt": "No authoritative scheme circular linked yet.",
                "verification_status": "UNVERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "unverified_business_rule", "attribute_name": "owns_business", "operator": "equals", "expected_value": True, "description": "Unverified business ownership condition (excluded from definitive assessment).", "is_mandatory": True, "is_verified": False},
        ],
        "documents": [
            {"document_name": "Udyam Registration (Confirm on official portal)", "category": "business", "is_mandatory": True, "notes": "Unverified requirement."},
        ],
        "benefits": [
            {"title": "Unverified Grant Benefit", "benefit_type": "subsidy", "amount_or_limit": "Unknown (Unverified)", "details": "Do not rely on unverified amounts.", "is_verified": False},
        ],
        "steps": [
            {"step_number": 1, "title": "Confirm Status on myscheme.gov.in", "description": "Verify whether a current state circular is active before preparing an application.", "portal_url": "https://www.myscheme.gov.in"},
        ],
    },
]

CATEGORIES = CATEGORIES + EXTRA_CATEGORIES
SCHEMES_DATA = SCHEMES_DATA + EXTRA_SCHEMES_DATA + PHASE3_SCHEMES_DATA + V4_SCHEMES_DATA + V5_SCHEMES_DATA
