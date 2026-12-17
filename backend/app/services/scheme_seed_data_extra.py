"""Additional verified government scheme records retrieved on 2026-12-17."""

EXTRA_CATEGORIES = [
    {
        "slug": "women-entrepreneurship",
        "name": "Women & Financial Inclusion",
        "name_hi": "महिला एवं वित्तीय समावेशन",
        "name_mr": "महिला आणि आर्थिक सक्षमीकरण",
        "description": "Women-focused savings, self-help group livelihoods, and enterprise support.",
        "icon_name": "Users",
    },
    {
        "slug": "rural-development",
        "name": "Rural Development & Livelihoods",
        "name_hi": "ग्रामीण विकास और आजीविका",
        "name_mr": "ग्रामीण विकास आणि उपजीविका",
        "description": "Guaranteed rural wage employment, rural skilling, and SHG livelihood programmes.",
        "icon_name": "Home",
    },
]

EXTRA_SCHEMES_DATA = [
    {
        "slug": "cgtmse-credit-guarantee",
        "official_name": "Credit Guarantee Fund Trust for Micro and Small Enterprises (CGTMSE)",
        "short_name": "CGTMSE Guarantee",
        "category_slug": "business-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of MSME & SIDBI",
        "short_description": "Collateral-free credit guarantee coverage up to ₹10 crore per borrower for Udyam-registered Micro and Small Enterprises.",
        "detailed_description": (
            "Jointly set up by the Ministry of MSME and SIDBI, CGTMSE provides 75% to 85% credit guarantee coverage "
            "to Member Lending Institutions (commercial banks and NBFCs) extending collateral-free loans to MSEs."
        ),
        "intended_beneficiaries": ["Udyam-registered Micro & Small Enterprises", "Women & SC/ST entrepreneurs"],
        "benefit_summary": "75%-85% credit guarantee cover on collateral-free MSE loans up to ₹10 crore per borrower.",
        "financial_limit_display": "Guarantee ceiling up to ₹10 Crore (75%-85% coverage)",
        "is_loan_scheme": True,
        "is_subsidy_scheme": False,
        "official_application_url": "https://www.cgtmse.in",
        "official_info_url": "https://msme.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Available through Member Lending Institutions (MLIs); requires valid Udyam Registration."],
        "uncertainty_notes": "Annual guarantee fees and bank interest rates depend on the lending institution and loan risk profile.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "सीजीटीएमएसई (CGTMSE)", "short_description": "उद्यम-पंजीकृत सूक्ष्म एवं लघु उद्यमों को ₹10 करोड़ तक बिना गारंटी ऋण हेतु क्रेडिट गारंटी।"},
            "mr": {"short_name": "सीजीटीएमएसई (CGTMSE)", "short_description": "उद्यम-नोंदणीकृत सूक्ष्म व लघु उद्योगांसाठी ₹10 कोटीपर्यंत तारणमुक्त कर्ज हमी."},
        },
        "sources": [
            {
                "source_title": "CGTMSE Official Portal",
                "source_url": "https://www.cgtmse.in",
                "authority": "Ministry of MSME & SIDBI",
                "supported_fields": ["financial_limit_display", "eligibility_rules", "benefits"],
                "excerpt": "Ceiling raised to ₹10 crore; 75%-85% guarantee coverage for Udyam-registered MSEs.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "owns_mse", "attribute_name": "owns_business", "operator": "equals", "expected_value": True, "description": "Applicant must operate an eligible Micro or Small Enterprise.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Udyam Registration Certificate", "category": "business", "is_mandatory": True, "notes": "Required for MSE classification."},
            {"document_name": "Bank Loan Application & Project Report", "category": "business", "is_mandatory": True, "notes": "Submitted to Member Lending Institution."},
        ],
        "benefits": [
            {"title": "Credit Guarantee Cover", "benefit_type": "credit_guarantee", "amount_or_limit": "Up to ₹10 Crore facility (75%-85%)", "details": "Enables banks to sanction collateral-free credit to MSEs.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Obtain Udyam Registration & Apply via MLI Bank", "description": "Banks/NBFCs submit CGTMSE guarantee coverage requests directly.", "portal_url": "https://www.cgtmse.in"},
        ],
    },
    {
        "slug": "agriculture-infrastructure-fund",
        "official_name": "Agriculture Infrastructure Fund (AIF)",
        "short_name": "Agriculture Infra Fund",
        "category_slug": "agriculture-farmers",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Agriculture & Farmers Welfare, Government of India",
        "short_description": "3% p.a. interest subvention up to 7 years on loans up to ₹2 crore for post-harvest management & community farming assets.",
        "detailed_description": (
            "AIF provides medium- to long-term debt financing with 3% annual interest subvention (capped at ₹2 crore principal per project) "
            "and CGTMSE credit guarantee fee reimbursement for farmers, FPOs, PACS, SHGs, and agri-entrepreneurs."
        ),
        "intended_beneficiaries": ["Farmers", "FPOs & PACS", "SHGs", "Agri-entrepreneurs & startups"],
        "benefit_summary": "3% p.a. interest subvention for up to 7 years on loans up to ₹2 crore + CGTMSE guarantee support.",
        "financial_limit_display": "3% interest subvention on up to ₹2 Crore (max 7 years)",
        "is_loan_scheme": True,
        "is_subsidy_scheme": True,
        "official_application_url": "https://agriinfra.dac.gov.in",
        "official_info_url": "https://agriinfra.dac.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Interest subvention is capped at ₹2 crore principal per project in one location."],
        "uncertainty_notes": "Project viability is evaluated by participating lending institutions.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "कृषि अवसंरचना कोष (AIF)", "short_description": "₹2 करोड़ तक की फसल-उपरांत कृषि परियोजनाओं पर 7 वर्ष तक 3% वार्षिक ब्याज अनुदान।"},
            "mr": {"short_name": "कृषी पायाभूत सुविधा निधी (AIF)", "short_description": "₹2 कोटीपर्यंतच्या काढणीनंतरच्या कृषी प्रकल्पांसाठी 7 वर्षांपर्यंत 3% व्याज अनुदान."},
        },
        "sources": [
            {
                "source_title": "Agriculture Infrastructure Fund Official Portal",
                "source_url": "https://agriinfra.dac.gov.in",
                "authority": "Department of Agriculture & Farmers Welfare",
                "supported_fields": ["financial_limit_display", "benefits", "official_application_url"],
                "excerpt": "3% p.a. interest subvention up to ₹2 crore for max 7 years plus CGTMSE fee support.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "agri_or_biz", "attribute_name": "is_farmer", "operator": "equals", "expected_value": True, "description": "Eligible entities include farmers, FPOs, PACS, SHGs, and agri-entrepreneurs.", "is_mandatory": False, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Detailed Project Report (Post-harvest / Cold Storage / Processing)", "category": "agriculture", "is_mandatory": True, "notes": "Submitted on agriinfra.dac.gov.in."},
        ],
        "benefits": [
            {"title": "Interest Subvention", "benefit_type": "subsidy", "amount_or_limit": "3% p.a. up to ₹2 Crore (7 years)", "details": "Reduces effective borrowing cost for agri infrastructure.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register at agriinfra.dac.gov.in", "description": "Submit DPR and select lending bank for appraisal.", "portal_url": "https://agriinfra.dac.gov.in"},
        ],
    },
    {
        "slug": "namo-shetkari-maharashtra",
        "official_name": "Namo Shetkari Mahasanman Nidhi Yojana (Maharashtra)",
        "short_name": "Namo Shetkari Yojana",
        "category_slug": "agriculture-farmers",
        "jurisdiction": "state",
        "state_name": "Maharashtra",
        "responsible_authority": "Department of Agriculture, Government of Maharashtra",
        "short_description": "Additional ₹6,000/year Maharashtra state top-up for approved PM-KISAN farmer beneficiaries (₹12,000/year combined).",
        "detailed_description": (
            "Namo Shetkari Mahasanman Nidhi provides ₹6,000 annually in three installments of ₹2,000 directly to Maharashtra farmers "
            "who are active, eKYC-compliant beneficiaries under PM-KISAN."
        ),
        "intended_beneficiaries": ["Maharashtra PM-KISAN beneficiary farmers"],
        "benefit_summary": "₹6,000 per year state top-up in three ₹2,000 installments (no separate application required if enrolled in PM-KISAN).",
        "financial_limit_display": "₹6,000 / year state top-up (₹12,000 total with PM-KISAN)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://nsmny.mahait.org",
        "official_info_url": "https://krishi.maharashtra.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Requires active PM-KISAN eligibility, Maharashtra landholding, eKYC, and NPCI-seeded bank account."],
        "uncertainty_notes": "No separate form is required; eligibility maps from the PM-KISAN database.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "नमो शेतकरी महासन्मान निधि", "short_description": "महाराष्ट्र के पीएम-किसान लाभार्थी किसानों को अतिरिक्त ₹6,000 प्रति वर्ष सहायता।"},
            "mr": {"short_name": "नमो शेतकरी महासन्मान निधी", "short_description": "महाराष्ट्रातील पीएम-किसान पात्र शेतकऱ्यांना राज्य शासनाचा वार्षिक ₹6,000 अतिरिक्त निधी."},
        },
        "sources": [
            {
                "source_title": "Namo Shetkari Portal & Maharashtra Agriculture Department",
                "source_url": "https://nsmny.mahait.org",
                "authority": "Government of Maharashtra",
                "supported_fields": ["financial_limit_display", "eligibility_rules", "benefits"],
                "excerpt": "₹6,000/year state top-up for Maharashtra PM-KISAN beneficiaries; no separate application required.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "mh_resident", "attribute_name": "state", "operator": "equals", "expected_value": "Maharashtra", "description": "Applicant must be a Maharashtra farmer.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "is_farmer", "attribute_name": "is_farmer", "operator": "equals", "expected_value": True, "description": "Must be an eligible PM-KISAN landholding farmer.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "landholding", "attribute_name": "has_landholding", "operator": "equals", "expected_value": True, "description": "Cultivable land must be recorded in state land records (7/12).", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "PM-KISAN Registration & eKYC Confirmation", "category": "agriculture", "is_mandatory": True, "notes": "Synced automatically from PM-KISAN."},
        ],
        "benefits": [
            {"title": "State Top-Up Income Support", "benefit_type": "direct_transfer", "amount_or_limit": "₹6,000 per year", "details": "Paid in 3 installments of ₹2,000 via DBT.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Ensure Active PM-KISAN & eKYC Status", "description": "Check beneficiary status on nsmny.mahait.org.", "portal_url": "https://nsmny.mahait.org"},
        ],
    },
    {
        "slug": "pm-suraksha-bima-yojana",
        "official_name": "Pradhan Mantri Suraksha Bima Yojana (PMSBY)",
        "short_name": "PM Suraksha Bima (PMSBY)",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Department of Financial Services, Ministry of Finance",
        "short_description": "Accidental death & disability insurance cover of ₹2 lakh (₹1 lakh partial disability) at ₹20/year premium for ages 18-70.",
        "detailed_description": (
            "PMSBY provides one-year renewable accidental death and disability cover of ₹2 lakh for death or total permanent disability "
            "and ₹1 lakh for partial permanent disability at an annual premium of ₹20 via bank auto-debit."
        ),
        "intended_beneficiaries": ["Bank account holders aged 18-70"],
        "benefit_summary": "₹2 lakh accidental death/total disability cover (₹1 lakh partial) for ₹20 per year.",
        "financial_limit_display": "₹2,00,000 cover at ₹20 / year premium",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://jansuraksha.gov.in",
        "official_info_url": "https://financialservices.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Covers accidental death/disability only; requires active bank account with auto-debit consent."],
        "uncertainty_notes": None,
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम सुरक्षा बीमा योजना", "short_description": "18-70 वर्ष के नागरिकों को मात्र ₹20 वार्षिक प्रीमियम पर ₹2 लाख दुर्घटना बीमा।"},
            "mr": {"short_name": "पीएम सुरक्षा विमा योजना", "short_description": "18-70 वयोगटासाठी फक्त ₹20 वार्षिक हप्त्यावर ₹2 लाख अपघात विमा संरक्षण."},
        },
        "sources": [
            {
                "source_title": "JanSuraksha Official Portal — PMSBY",
                "source_url": "https://jansuraksha.gov.in",
                "authority": "Department of Financial Services",
                "supported_fields": ["financial_limit_display", "eligibility_rules", "benefits"],
                "excerpt": "Age 18-70, ₹20/year premium, ₹2 lakh accidental death/total disability cover.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Minimum age 18 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_70", "attribute_name": "age", "operator": "less_than_or_equal", "expected_value": 70, "description": "Maximum age 70 years.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Savings Bank Account & Consent Form", "category": "income", "is_mandatory": True, "notes": "Available via bank branch or netbanking."},
        ],
        "benefits": [
            {"title": "Accidental Cover", "benefit_type": "insurance", "amount_or_limit": "₹2,00,000 (₹20/year premium)", "details": "₹2L death/total disability, ₹1L partial permanent disability.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Enroll via Bank or JanSuraksha", "description": "Submit auto-debit consent at your bank or via netbanking.", "portal_url": "https://jansuraksha.gov.in"},
        ],
    },
    {
        "slug": "pm-jeevan-jyoti-bima-yojana",
        "official_name": "Pradhan Mantri Jeevan Jyoti Bima Yojana (PMJJBY)",
        "short_name": "PM Jeevan Jyoti Bima (PMJJBY)",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Department of Financial Services, Ministry of Finance",
        "short_description": "Term life insurance cover of ₹2 lakh (death due to any cause) at ₹436/year premium for bank account holders aged 18-50.",
        "detailed_description": (
            "PMJJBY offers a renewable one-year life cover of ₹2 lakh payable to the nominee upon death due to any cause "
            "for subscribers joining between ages 18 and 50 at ₹436 per year."
        ),
        "intended_beneficiaries": ["Bank account holders aged 18-50"],
        "benefit_summary": "₹2 lakh life insurance cover at ₹436 per year annual premium.",
        "financial_limit_display": "₹2,00,000 life cover at ₹436 / year",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://jansuraksha.gov.in",
        "official_info_url": "https://financialservices.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Enrollment age is 18 to 50 years (coverage can continue up to age 55)."],
        "uncertainty_notes": None,
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम जीवन ज्योति बीमा", "short_description": "18-50 वर्ष के नागरिकों के लिए ₹436 वार्षिक पर ₹2 लाख जीवन बीमा सुरक्षा।"},
            "mr": {"short_name": "पीएम जीवन ज्योती विमा", "short_description": "18-50 वयोगटातील नागरिकांसाठी ₹436 वार्षिक हप्त्यावर ₹2 लाख जीवन विमा."},
        },
        "sources": [
            {
                "source_title": "JanSuraksha Official Portal — PMJJBY",
                "source_url": "https://jansuraksha.gov.in",
                "authority": "Department of Financial Services",
                "supported_fields": ["financial_limit_display", "eligibility_rules"],
                "excerpt": "₹436/year premium for ₹2 lakh life cover; joining age 18-50.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Minimum joining age 18 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_50", "attribute_name": "age", "operator": "less_than_or_equal", "expected_value": 50, "description": "Maximum joining age 50 years.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Savings Bank Account & Nominee KYC", "category": "income", "is_mandatory": True, "notes": "Auto-debit consent via bank."},
        ],
        "benefits": [
            {"title": "Life Insurance Cover", "benefit_type": "insurance", "amount_or_limit": "₹2,00,000 (₹436/year)", "details": "Payable to nominee for death due to any cause.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Enroll via Bank / Netbanking", "description": "Submit PMJJBY auto-debit form at your bank branch or online.", "portal_url": "https://jansuraksha.gov.in"},
        ],
    },
    {
        "slug": "sukanya-samriddhi-yojana",
        "official_name": "Sukanya Samriddhi Yojana (SSY)",
        "short_name": "Sukanya Samriddhi Yojana",
        "category_slug": "women-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "National Savings Institute, Ministry of Finance",
        "short_description": "Government-backed savings account for a girl child (opened before age 10) with ₹250 minimum and ₹1.5 lakh annual ceiling.",
        "detailed_description": (
            "SSY allows parents/guardians to open a dedicated savings account in the name of a resident Indian girl child below 10 years, "
            "with deposits from ₹250 to ₹1.5 lakh per financial year, 21-year maturity, and up to 50% partial withdrawal for higher education at age 18 or 10th pass."
        ),
        "intended_beneficiaries": ["Girl child below 10 years & parents/guardians"],
        "benefit_summary": "Long-term girl-child savings (₹250 min to ₹1.5L/yr max; 21-year maturity; 50% higher-education withdrawal option).",
        "financial_limit_display": "₹250 min to ₹1,50,000 / financial year deposit",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://www.nsiindia.gov.in",
        "official_info_url": "https://www.nsiindia.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Account must be opened before the girl child turns 10; generally limited to two girl children per family."],
        "uncertainty_notes": "Interest rates are notified quarterly by the Ministry of Finance.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "सुकन्या समृद्धि योजना", "short_description": "10 वर्ष से कम आयु की बालिका के लिए ₹250 से ₹1.5 लाख/वर्ष की सरकारी बचत योजना।"},
            "mr": {"short_name": "सुकन्या समृद्धी योजना", "short_description": "10 वर्षांखालील मुलीसाठी ₹250 ते ₹1.5 लाख वार्षिक गुंतवणुकीची शासकीय बचत योजना."},
        },
        "sources": [
            {
                "source_title": "National Savings Institute — SSY Rules",
                "source_url": "https://www.nsiindia.gov.in",
                "authority": "Ministry of Finance",
                "supported_fields": ["eligibility_rules", "financial_limit_display"],
                "excerpt": "Opened before age 10; ₹250 min, ₹1.5 lakh max/FY; 21-year maturity.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "girl_under_10", "attribute_name": "age", "operator": "less_than", "expected_value": 10, "description": "Beneficiary girl child must be below 10 years when opening the account.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Girl Child Birth Certificate", "category": "identity", "is_mandatory": True, "notes": "Confirms age below 10 years."},
            {"document_name": "Guardian Identity & Address Proof", "category": "address", "is_mandatory": True, "notes": "Submitted at Post Office or authorized bank."},
        ],
        "benefits": [
            {"title": "Girl Child Savings Scheme", "benefit_type": "savings", "amount_or_limit": "₹250 to ₹1,50,000 / year", "details": "Deposits up to 15 years; maturity at 21 years.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Visit Post Office or Authorized Bank", "description": "Submit SSY account opening form with birth certificate.", "portal_url": "https://www.nsiindia.gov.in"},
        ],
    },
    {
        "slug": "adip-disability-assistance",
        "official_name": "ADIP Scheme — Assistance to Disabled Persons for Aids & Appliances",
        "short_name": "ADIP Assistive Devices",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Department of Empowerment of Persons with Disabilities (DEPwD)",
        "short_description": "100% subsidy (family income ≤₹22,500/month) or 50% subsidy (₹22,501-₹30,000/month) for assistive devices with ≥40% disability & UDID.",
        "detailed_description": (
            "ADIP provides hearing aids, wheelchairs, tricycles (up to ₹50,000 motorized subsidy for severe ≥80% disability aged 16+), "
            "prostheses, and visual aids to Indian citizens with at least 40% disability and a valid UDID card/enrolment."
        ),
        "intended_beneficiaries": ["Persons with ≥40% disability", "UDID holders in eligible income slabs"],
        "benefit_summary": "100% subsidy (monthly income ≤₹22,500) or 50% subsidy (₹22,501-₹30,000/month) on assistive devices.",
        "financial_limit_display": "100% subsidy (≤₹22,500/mo) / 50% subsidy (≤₹30,000/mo)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://adip.depwd.gov.in",
        "official_info_url": "https://www.disabilityaffairs.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Family monthly income above ₹30,000 is ineligible; requires ≥40% disability certificate."],
        "uncertainty_notes": None,
        "faqs": [],
        "translations": {
            "hi": {"short_name": "एडिप (ADIP) दिव्यांग सहायता", "short_description": "40%+ दिव्यांगता और UDID धारकों को सहायक उपकरणों पर 50%-100% सरकारी अनुदान।"},
            "mr": {"short_name": "एडिप (ADIP) दिव्यांग सहाय्य", "short_description": "40%+ दिव्यांगत्व आणि UDID धारकांना सहाय्यक उपकरणांसाठी 50%-100% अनुदान."},
        },
        "sources": [
            {
                "source_title": "DEPwD ARJUN / ADIP Official Portal",
                "source_url": "https://adip.depwd.gov.in",
                "authority": "DEPwD, Ministry of Social Justice & Empowerment",
                "supported_fields": ["eligibility_rules", "financial_limit_display", "official_application_url"],
                "excerpt": "≥40% disability, UDID, 100% subsidy ≤₹22,500/mo, 50% subsidy ₹22,501-₹30,000/mo.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "disability_flag", "attribute_name": "disability_status", "operator": "equals", "expected_value": True, "description": "Applicant must have a valid ≥40% disability certificate / UDID.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "annual_income_360k", "attribute_name": "annual_income_inr", "operator": "less_than_or_equal", "expected_value": 360000, "description": "Family monthly income must be ₹30,000/month (₹3,60,000/year) or below.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "UDID Card / Enrolment & Disability Certificate (≥40%)", "category": "identity", "is_mandatory": True, "notes": "Issued by competent medical authority."},
            {"document_name": "Family Income Certificate", "category": "income", "is_mandatory": True, "notes": "Verifies ≤₹22,500/mo or ≤₹30,000/mo slab."},
        ],
        "benefits": [
            {"title": "Assistive Devices Subsidy", "benefit_type": "subsidy", "amount_or_limit": "50% to 100% cost subsidy", "details": "Re-issue every 3 years (5 years for motorized tricycles).", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Apply on ARJUN Portal or ALIMCO Camp", "description": "Submit UDID and income certificate at adip.depwd.gov.in.", "portal_url": "https://adip.depwd.gov.in"},
        ],
    },
    {
        "slug": "ddu-gky-rural-skills",
        "official_name": "Deen Dayal Upadhyaya Grameen Kaushalya Yojana (DDU-GKY)",
        "short_name": "DDU-GKY Rural Skills",
        "category_slug": "rural-development",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Rural Development (MoRD), Government of India",
        "short_description": "100% free placement-linked residential/non-residential skill training for rural youth aged 15-35 (45 for Women/PwD/PVTG).",
        "detailed_description": (
            "DDU-GKY funds free skill training, course materials, boarding/lodging, and wage-employment placement support "
            "for rural youth from BPL, MGNREGA (15+ days), RSBY, AAY, or NRLM SHG households."
        ),
        "intended_beneficiaries": ["Rural youth aged 15-35", "Women & PwD up to 45", "BPL/MGNREGA/NRLM households"],
        "benefit_summary": "Free training, boarding, lodging, and placement linkage with post-placement tracking.",
        "financial_limit_display": "100% Free Training + Boarding & Lodging",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://kaushalpanjee.nic.in",
        "official_info_url": "http://ddugky.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Targeted at eligible rural poor households (BPL, AAY, MGNREGA 15+ days, or NRLM SHG)."],
        "uncertainty_notes": None,
        "faqs": [],
        "translations": {
            "hi": {"short_name": "डीडीयू-जीकेवाई ग्रामीण कौशल", "short_description": "ग्रामीण युवाओं (15-35 वर्ष) के लिए निःशुल्क आवासीय कौशल प्रशिक्षण और रोजगार प्लेसमेंट।"},
            "mr": {"short_name": "डीडीयू-जीकेवाय ग्रामीण कौशल्य", "short_description": "ग्रामीण युवकांसाठी (15-35 वर्षे) मोफत निवास व कौशल्य प्रशिक्षण आणि रोजगार संधी."},
        },
        "sources": [
            {
                "source_title": "DDU-GKY & Kaushal Panjee Official Portals",
                "source_url": "https://kaushalpanjee.nic.in",
                "authority": "Ministry of Rural Development",
                "supported_fields": ["eligibility_rules", "benefits", "official_application_url"],
                "excerpt": "Rural youth 15-35 (45 special groups) from BPL/AAY/MGNREGA/NRLM households; free training & placement.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "rural_res", "attribute_name": "residence_type", "operator": "equals", "expected_value": "rural", "description": "Targeted at rural households.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_15", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 15, "description": "Minimum age 15 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_45", "attribute_name": "age", "operator": "less_than_or_equal", "expected_value": 45, "description": "Age limit 35 years (up to 45 for women, PwDs, Transgender, PVTGs).", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "BPL / AAY / MGNREGA Job Card / NRLM SHG Proof", "category": "income", "is_mandatory": True, "notes": "Confirms eligible rural household status."},
            {"document_name": "Age & Education Proof", "category": "education", "is_mandatory": True, "notes": "Registered via Kaushal Panjee."},
        ],
        "benefits": [
            {"title": "Free Placement-Linked Training", "benefit_type": "training", "amount_or_limit": "₹0 (Free + Boarding/Lodging)", "details": "Includes post-placement mentoring.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register on Kaushal Panjee", "description": "Submit training preferences at kaushalpanjee.nic.in.", "portal_url": "https://kaushalpanjee.nic.in"},
        ],
    },
    {
        "slug": "mgnrega-rural-employment",
        "official_name": "Mahatma Gandhi National Rural Employment Guarantee Act (MGNREGA)",
        "short_name": "MGNREGA (100 Days Work)",
        "category_slug": "rural-development",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Rural Development, Government of India",
        "short_description": "Legal guarantee of up to 100 days of unskilled manual wage employment per financial year for rural households (age 18+).",
        "detailed_description": (
            "Every rural household whose adult members (18+) volunteer for unskilled manual work can register at the Gram Panchayat "
            "for a Job Card and demand up to 100 days of wage employment per financial year within 15 days."
        ),
        "intended_beneficiaries": ["Rural households", "Adult rural workers (18+)"],
        "benefit_summary": "Up to 100 days guaranteed wage employment/year via DBT within 15 days of written work demand.",
        "financial_limit_display": "100 days/year guaranteed rural wage employment",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://nrega.nic.in",
        "official_info_url": "https://nrega.nic.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Applies to rural areas only; requires Gram Panchayat Job Card for unskilled manual work."],
        "uncertainty_notes": "Daily wage rates are notified state-wise by the Central Government.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "मनरेगा (100 दिन रोजगार)", "short_description": "ग्रामीण परिवारों के वयस्क सदस्यों (18+) को प्रति वर्ष 100 दिनों के अकुशल रोजगार की गारंटी।"},
            "mr": {"short_name": "मनरेगा (100 दिवस रोजगार)", "short_description": "ग्रामीण कुटुंबातील प्रौढ सदस्यांना (18+) वर्षातून 100 दिवस अकुशल रोजगाराची कायदेशीर हमी."},
        },
        "sources": [
            {
                "source_title": "MGNREGA Official Portal",
                "source_url": "https://nrega.nic.in",
                "authority": "Ministry of Rural Development",
                "supported_fields": ["eligibility_rules", "benefits", "official_application_url"],
                "excerpt": "Rural households, adult members 18+, 100 days guaranteed wage employment via Gram Panchayat Job Card.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "rural_area", "attribute_name": "residence_type", "operator": "equals", "expected_value": "rural", "description": "Applicant household must reside in a rural area.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Adult household member aged 18+.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Gram Panchayat Job Card Registration & Bank Account", "category": "address", "is_mandatory": True, "notes": "Issued free by Gram Panchayat."},
        ],
        "benefits": [
            {"title": "100-Day Wage Guarantee", "benefit_type": "direct_transfer", "amount_or_limit": "Up to 100 days / FY", "details": "Wages paid directly to Aadhaar/Job Card bank account.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Apply for Job Card at Gram Panchayat", "description": "Register adult household members and submit work demand.", "portal_url": "https://nrega.nic.in"},
        ],
    },
    {
        "slug": "day-nrlm-lakhpati-didi",
        "official_name": "DAY-NRLM & Lakhpati Didi Self-Help Group Initiative",
        "short_name": "Lakhpati Didi (DAY-NRLM)",
        "category_slug": "women-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Rural Development (MoRD)",
        "short_description": "Skill training, revolving funds, and bank credit linkages enabling rural SHG women to achieve ₹1 lakh+ sustainable annual income.",
        "detailed_description": (
            "Implemented under Deendayal Antyodaya Yojana – National Rural Livelihoods Mission (DAY-NRLM), Lakhpati Didi provides "
            "enterprise training, community investment funds, and interest-subvented bank credit for rural women SHG members."
        ),
        "intended_beneficiaries": ["Rural women", "DAY-NRLM Self-Help Group members"],
        "benefit_summary": "SHG skill training, revolving fund access, and enterprise credit linkages (often up to ₹5 lakh via banks).",
        "financial_limit_display": "SHG Credit Linkage & Capacity Support",
        "is_loan_scheme": True,
        "is_subsidy_scheme": True,
        "official_application_url": "https://aajeevika.gov.in",
        "official_info_url": "https://lakhpatididi.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Applicant must be a rural woman actively enrolled in a registered DAY-NRLM Self-Help Group."],
        "uncertainty_notes": None,
        "faqs": [],
        "translations": {
            "hi": {"short_name": "लखपति दीदी (DAY-NRLM)", "short_description": "ग्रामीण स्वयं सहायता समूह की महिलाओं को प्रशिक्षण और आजीविका ऋण सहायता।"},
            "mr": {"short_name": "लखपती दिदी (DAY-NRLM)", "short_description": "ग्रामीण बचत गटातील महिलांना कौशल्य प्रशिक्षण व व्यवसाय कर्ज सहाय्य."},
        },
        "sources": [
            {
                "source_title": "DAY-NRLM Aajeevika & Lakhpati Didi Portals",
                "source_url": "https://aajeevika.gov.in",
                "authority": "Ministry of Rural Development",
                "supported_fields": ["eligibility_rules", "benefits", "official_application_url"],
                "excerpt": "Active DAY-NRLM SHG rural women members receive training, revolving funds, and bank credit linkages.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "rural_res", "attribute_name": "residence_type", "operator": "equals", "expected_value": "rural", "description": "Applicant must belong to a rural household.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "female_member", "attribute_name": "gender", "operator": "equals", "expected_value": "Female", "description": "Targeted at rural women SHG members.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "DAY-NRLM Self-Help Group Membership Record", "category": "business", "is_mandatory": True, "notes": "Tracked via LokOS / block mission office."},
        ],
        "benefits": [
            {"title": "SHG Livelihood Training & Credit", "benefit_type": "training", "amount_or_limit": "Target ₹1L+ annual household income", "details": "Revolving funds and subvented enterprise loans.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Join Local DAY-NRLM SHG & Prepare Livelihood Plan", "description": "Coordinate with Community Resource Persons (CRPs) and Block Mission Unit.", "portal_url": "https://aajeevika.gov.in"},
        ],
    },
    {
        "slug": "pm-sym-shram-yogi-maandhan",
        "official_name": "Pradhan Mantri Shram Yogi Maan-dhan (PM-SYM)",
        "short_name": "PM-SYM Pension",
        "category_slug": "employment-skills",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Labour and Employment, Government of India",
        "short_description": "Assured ₹3,000/month pension from age 60 with equal government matching contribution for unorganised workers (age 18-40, ≤₹15,000/mo).",
        "detailed_description": (
            "PM-SYM is a voluntary contributory pension scheme where unorganised workers aged 18-40 earning ≤₹15,000/month "
            "receive a minimum assured ₹3,000/month pension after age 60, with 50% family pension to spouse."
        ),
        "intended_beneficiaries": ["Unorganised workers aged 18-40", "Workers earning ≤₹15,000/month"],
        "benefit_summary": "Minimum assured pension of ₹3,000/month at age 60 with 1:1 central government matching contribution.",
        "financial_limit_display": "₹3,000 / month assured pension at age 60",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://www.maandhan.in",
        "official_info_url": "https://www.labour.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Not eligible if covered under NPS, EPFO, ESIC, or if an income tax payer."],
        "uncertainty_notes": None,
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम श्रम योगी मानधन", "short_description": "18-40 वर्ष के असंगठित कामगारों (≤₹15,000/माह) को 60 वर्ष बाद ₹3,000 मासिक पेंशन।"},
            "mr": {"short_name": "पीएम श्रम योगी मानधन", "short_description": "18-40 वयोगटातील असंघटित कामगारांना (≤₹15,000/माह) वयाच्या 60 नंतर ₹3,000 मासिक पेन्शन."},
        },
        "sources": [
            {
                "source_title": "Ministry of Labour & Maan-dhan Official Portal",
                "source_url": "https://www.maandhan.in",
                "authority": "Ministry of Labour and Employment",
                "supported_fields": ["eligibility_rules", "benefits", "exclusions"],
                "excerpt": "Age 18-40, monthly income ≤₹15,000, non-taxpayer, not under EPFO/ESIC/NPS; ₹3,000/month pension.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_18", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Entry age must be at least 18 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_40", "attribute_name": "age", "operator": "less_than_or_equal", "expected_value": 40, "description": "Entry age must be at most 40 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "income_180k", "attribute_name": "annual_income_inr", "operator": "less_than_or_equal", "expected_value": 180000, "description": "Monthly income must be ₹15,000/month (₹1,80,000/year) or less.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "non_tax", "attribute_name": "is_taxpayer", "operator": "equals", "expected_value": False, "description": "Applicant must not be an income tax payer.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Savings Bank / Jan-Dhan Passbook with IFSC", "category": "income", "is_mandatory": True, "notes": "For monthly auto-debit (₹55-₹200 based on entry age)."},
        ],
        "benefits": [
            {"title": "Assured Monthly Pension", "benefit_type": "pension", "amount_or_limit": "₹3,000 / month at age 60", "details": "Equal government matching contribution; 50% family pension to spouse.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Enroll at CSC or maandhan.in", "description": "Complete self-registration or CSC biometric enrollment with bank IFSC.", "portal_url": "https://www.maandhan.in"},
        ],
    },
]
