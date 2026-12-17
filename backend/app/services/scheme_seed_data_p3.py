"""Phase 3 curated verified scheme records, All-India State/UT portal directory,
verified helplines, and official citizen service/certificate records.

All URLs, limits, and rules added here were verified against official `.gov.in` portals
retrieved on 2026-12-17. Unknown deadlines or state variations are clearly noted.
"""

PHASE3_SCHEMES_DATA = [
    {
        "slug": "pm-surya-ghar-muft-bijli",
        "official_name": "PM Surya Ghar: Muft Bijli Yojana",
        "short_name": "PM Surya Ghar Solar",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of New and Renewable Energy (MNRE), Government of India",
        "short_description": "Central Financial Assistance (subsidy) for residential rooftop solar installations up to ₹78,000.",
        "detailed_description": (
            "PM Surya Ghar: Muft Bijli Yojana promotes residential rooftop solar systems aiming to provide up to "
            "300 units of free electricity per month. Subsidy is transferred via DBT after DISCOM feasibility approval, "
            "installation by a registered vendor, inspection, and net-meter commissioning."
        ),
        "intended_beneficiaries": ["Residential electricity consumers", "Group Housing Societies (GHS/RWA)"],
        "benefit_summary": "Subsidy of ₹30,000 (1 kW), ₹60,000 (2 kW), capped at ₹78,000 for 3 kW to 10 kW residential systems.",
        "financial_limit_display": "Up to ₹78,000 Residential Subsidy",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://pmsuryaghar.gov.in",
        "official_info_url": "https://www.myscheme.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Must have valid residential electricity connection with state DISCOM; GHS/RWA capped separately at ₹18,000/kW up to 500 kW."],
        "uncertainty_notes": "Actual monthly electricity savings depend on roof irradiance, DISCOM net-metering tariff, and consumption.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम सूर्य घर मुफ्त बिजली", "short_description": "आवासीय रूफटॉप सोलर के लिए 1 kW पर ₹30,000, 2 kW पर ₹60,000 और 3+ kW पर अधिकतम ₹78,000 सब्सिडी।"},
            "mr": {"short_name": "पीएम सूर्य घर मोफत वीज", "short_description": "घरगुती रूफटॉप सोलरसाठी 1 kW ला ₹30,000, 2 kW ला ₹60,000 व 3+ kW ला कमाल ₹78,000 अनुदान."},
        },
        "sources": [
            {
                "source_title": "PM Surya Ghar National Portal",
                "source_url": "https://pmsuryaghar.gov.in",
                "authority": "Ministry of New and Renewable Energy (MNRE)",
                "supported_fields": ["financial_limit_display", "benefits", "application_steps"],
                "excerpt": "Subsidy: ₹30,000 (1 kW), ₹60,000 (2 kW), ₹78,000 maximum cap for systems >= 3 kW.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "age_adult", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 18, "description": "Applicant must be at least 18 years old with a valid residential electricity connection.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Latest Electricity Bill (Consumer Number & DISCOM)", "category": "address", "is_mandatory": True, "notes": "Must match residential property."},
            {"document_name": "Bank Account Details for DBT Subsidy", "category": "financial", "is_mandatory": True, "notes": "Subsidy is credited after net-meter installation."},
        ],
        "benefits": [
            {"title": "Central Financial Assistance (1 kW - 3+ kW)", "benefit_type": "subsidy", "amount_or_limit": "₹30,000 (1 kW) / ₹60,000 (2 kW) / ₹78,000 max (3+ kW)", "details": "Direct Benefit Transfer after DISCOM inspection.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register on pmsuryaghar.gov.in", "description": "Register using State, DISCOM, and Consumer Account Number.", "portal_url": "https://pmsuryaghar.gov.in"},
            {"step_number": 2, "title": "Apply & Obtain Feasibility", "description": "Apply for rooftop solar feasibility approval from your DISCOM.", "portal_url": "https://pmsuryaghar.gov.in"},
            {"step_number": 3, "title": "Install via Registered Vendor & Claim Subsidy", "description": "Complete installation, net-meter inspection, and bank detail submission.", "portal_url": "https://pmsuryaghar.gov.in"},
        ],
    },
    {
        "slug": "majhi-ladki-bahin-maharashtra",
        "official_name": "Mukhyamantri - Majhi Ladki Bahin Yojana (Maharashtra)",
        "short_name": "Majhi Ladki Bahin (MH)",
        "category_slug": "women-entrepreneurship",
        "jurisdiction": "state",
        "state_name": "Maharashtra",
        "responsible_authority": "Women and Child Development Department, Government of Maharashtra",
        "short_description": "₹1,500 per month DBT financial assistance for eligible women aged 21-65 in Maharashtra.",
        "detailed_description": (
            "A Maharashtra State welfare programme providing ₹1,500 per month via Direct Benefit Transfer (DBT) "
            "to eligible married, widowed, divorced, abandoned, destitute women, and one unmarried woman per family "
            "in Maharashtra whose annual family income does not exceed ₹2.50 lakh."
        ),
        "intended_beneficiaries": ["Resident women of Maharashtra (21-65 years)", "Families with annual income <= ₹2.50 lakh"],
        "benefit_summary": "₹1,500 per month directly credited via Aadhaar-linked DBT.",
        "financial_limit_display": "₹1,500 / month DBT",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://ladakibahin.maharashtra.gov.in",
        "official_info_url": "https://ladakibahin.maharashtra.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Applicable only to Maharashtra residents aged 21-65 with family income <= ₹2.50 lakh. Helpline: 181."],
        "uncertainty_notes": "Check active enrolment windows and e-KYC requirements directly on ladakibahin.maharashtra.gov.in.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "माझी लाडकी बहिण (महाराष्ट्र)", "short_description": "महाराष्ट्र की पात्र महिलाओं (21-65 वर्ष, पारिवारिक आय <= ₹2.50 लाख) को ₹1,500 प्रति माह सहायता।"},
            "mr": {"short_name": "मुख्यमंत्री माझी लाडकी बहीण योजना", "short_description": "महाराष्ट्रातील पात्र महिलांना (वय 21-65, वार्षिक उत्पन्न <= ₹2.50 लाख) दरमहा ₹1,500 DBT मदत."},
        },
        "sources": [
            {
                "source_title": "Mukhyamantri Majhi Ladki Bahin Official Portal",
                "source_url": "https://ladakibahin.maharashtra.gov.in",
                "authority": "Government of Maharashtra",
                "supported_fields": ["benefits", "eligibility_rules", "application_steps"],
                "excerpt": "₹1,500/month DBT for Maharashtra resident women aged 21-65 years with annual family income <= ₹2.50 lakh.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "mh_state", "attribute_name": "state", "operator": "equals", "expected_value": "Maharashtra", "description": "Applicant must be a resident of Maharashtra.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "female_gender", "attribute_name": "gender", "operator": "equals", "expected_value": "Female", "description": "Applicable to eligible women applicants.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_min_21", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 21, "description": "Minimum age 21 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "age_max_65", "attribute_name": "age", "operator": "less_than_or_equal", "expected_value": 65, "description": "Maximum age 65 years.", "is_mandatory": True, "is_verified": True},
            {"rule_key": "income_max_250k", "attribute_name": "annual_income_inr", "operator": "less_than_or_equal", "expected_value": 250000, "description": "Annual family income must not exceed ₹2,50,000.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Maharashtra Domicile / Residence Proof", "category": "address", "is_mandatory": True, "notes": "15-year domicile or valid ration/voter/birth record per official list."},
            {"document_name": "Family Income Proof / Yellow or Orange Ration Card", "category": "income", "is_mandatory": True, "notes": "Confirms income <= ₹2.50 lakh."},
            {"document_name": "Aadhaar-Seeded Bank Account in Applicant Name", "category": "financial", "is_mandatory": True, "notes": "For DBT credit."},
        ],
        "benefits": [
            {"title": "Monthly Financial Assistance", "benefit_type": "dbt_cash", "amount_or_limit": "₹1,500 per month", "details": "Transferred via Direct Benefit Transfer.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Visit ladakibahin.maharashtra.gov.in or Assisted Centre", "description": "Apply via portal, Nari Shakti Dut app, Anganwadi worker, or Aaple Sarkar Kendra.", "portal_url": "https://ladakibahin.maharashtra.gov.in"},
        ],
    },
    {
        "slug": "pm-jan-dhan-yojana",
        "official_name": "Pradhan Mantri Jan-Dhan Yojana (PMJDY)",
        "short_name": "PM Jan-Dhan Yojana",
        "category_slug": "social-welfare-housing",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Department of Financial Services, Ministry of Finance",
        "short_description": "Zero-balance Basic Savings Bank Deposit Account with RuPay debit card, ₹2 lakh accident cover, and up to ₹10,000 overdraft.",
        "detailed_description": (
            "PMJDY provides universal access to banking facilities with zero minimum balance requirement, "
            "RuPay Debit Card carrying inbuilt accident insurance of ₹2 lakh (for accounts opened after August 28, 2018), "
            "and an overdraft facility up to ₹10,000 for one earning member per family after 6 months of satisfactory operation."
        ),
        "intended_beneficiaries": ["Unbanked Indian citizens", "Low-income households seeking DBT-ready accounts"],
        "benefit_summary": "Zero-balance BSBD account + ₹2 lakh RuPay accident cover + overdraft up to ₹10,000.",
        "financial_limit_display": "Zero-Balance + ₹10,000 OD + ₹2L Accident Cover",
        "is_loan_scheme": False,
        "is_subsidy_scheme": False,
        "official_application_url": "https://pmjdy.gov.in",
        "official_info_url": "https://pmjdy.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Overdraft up to ₹10,000 limited to one member per family, aged 18-65, after 6 months active account operation."],
        "uncertainty_notes": "Accident cover requires periodic RuPay card usage per prevailing NPCI/insurer terms.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम जन-धन योजना", "short_description": "शून्य बैलेंस बैंक खाता, ₹2 लाख दुर्घटना बीमा (रुपे कार्ड) और ₹10,000 तक ओवरड्राफ्ट सुविधा।"},
            "mr": {"short_name": "पीएम जन-धन योजना", "short_description": "शून्य शिल्लक बँक खाते, ₹2 लाख अपघात विमा (रुपे कार्ड) आणि ₹10,000 पर्यंत ओव्हरड्राफ्ट."},
        },
        "sources": [
            {
                "source_title": "PMJDY Official Portal",
                "source_url": "https://pmjdy.gov.in",
                "authority": "Department of Financial Services, Ministry of Finance",
                "supported_fields": ["benefits", "eligibility_rules"],
                "excerpt": "Zero minimum balance BSBD account; ₹2 lakh RuPay accidental cover (post Aug 28, 2018); Overdraft up to ₹10,000.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "od_age_18_65", "attribute_name": "age", "operator": "greater_than_or_equal", "expected_value": 10, "description": "Account can be opened from age 10+ (overdraft eligibility 18-65 years).", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Officially Valid KYC Document (Voter ID, Driving Licence, Passport, etc.)", "category": "identity", "is_mandatory": True, "notes": "Small Account option exists if KYC documents are pending."},
        ],
        "benefits": [
            {"title": "Overdraft & RuPay Accident Cover", "benefit_type": "financial_inclusion", "amount_or_limit": "₹10,000 OD + ₹2 Lakh RuPay Cover", "details": "No minimum balance required.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Visit Nearest Bank Branch or Bank Mitra", "description": "Submit PMJDY Account Opening Form with valid KYC.", "portal_url": "https://pmjdy.gov.in"},
        ],
    },
    {
        "slug": "pm-matru-vandana-yojana",
        "official_name": "Pradhan Mantri Matru Vandana Yojana (PMMVY)",
        "short_name": "PM Matru Vandana (PMMVY)",
        "category_slug": "women-entrepreneurship",
        "jurisdiction": "central",
        "state_name": None,
        "responsible_authority": "Ministry of Women and Child Development (WCD)",
        "short_description": "Maternity cash incentive of ₹5,000 for first child and ₹6,000 if second child is a girl via DBT.",
        "detailed_description": (
            "PMMVY provides partial wage-loss compensation to pregnant women and lactating mothers (PW&LM): "
            "₹5,000 for the first living child and ₹6,000 under PMMVY 2.0 in a single installment if the second child is a girl."
        ),
        "intended_beneficiaries": ["Pregnant women and lactating mothers (excluding regular govt/PSU employees)"],
        "benefit_summary": "₹5,000 DBT for first child; ₹6,000 DBT if second child is a girl.",
        "financial_limit_display": "₹5,000 (1st child) / ₹6,000 (2nd girl child)",
        "is_loan_scheme": False,
        "is_subsidy_scheme": True,
        "official_application_url": "https://pmmvy.wcd.gov.in",
        "official_info_url": "https://wcd.gov.in",
        "verification_status": "VERIFIED",
        "exclusions": ["Excludes women in regular employment with Central/State Governments or PSUs receiving similar maternity benefits."],
        "uncertainty_notes": "Confirm state-specific socio-economic criteria under PMMVY 2.0 at your local Anganwadi centre.",
        "faqs": [],
        "translations": {
            "hi": {"short_name": "पीएम मातृ वंदना योजना", "short_description": "पहली संतान पर ₹5,000 और दूसरी संतान बालिका होने पर ₹6,000 मातृत्व सहायता।"},
            "mr": {"short_name": "पीएम मातृ वंदना योजना", "short_description": "पहिल्या अपत्यासाठी ₹5,000 व दुसरे अपत्य मुलगी असल्यास ₹6,000 मातृत्व लाभ."},
        },
        "sources": [
            {
                "source_title": "Ministry of WCD PMMVY Portal",
                "source_url": "https://pmmvy.wcd.gov.in",
                "authority": "Ministry of Women and Child Development",
                "supported_fields": ["benefits", "exclusions", "official_application_url"],
                "excerpt": "₹5,000 for first child; ₹6,000 for second child subject to the second child being a girl.",
                "verification_status": "VERIFIED",
            }
        ],
        "rules": [
            {"rule_key": "female_applicant", "attribute_name": "gender", "operator": "equals", "expected_value": "Female", "description": "Applicable to eligible pregnant women & lactating mothers.", "is_mandatory": True, "is_verified": True},
        ],
        "documents": [
            {"document_name": "Mother and Child Protection (MCP) Card", "category": "health", "is_mandatory": True, "notes": "Issued at health/Anganwadi centre."},
            {"document_name": "Aadhaar-Seeded Bank/Post Office Account", "category": "financial", "is_mandatory": True, "notes": "For DBT credit."},
        ],
        "benefits": [
            {"title": "Maternity Cash Incentive", "benefit_type": "dbt_cash", "amount_or_limit": "₹5,000 (1st) / ₹6,000 (2nd Girl Child)", "details": "Paid directly via DBT.", "is_verified": True},
        ],
        "steps": [
            {"step_number": 1, "title": "Register at Anganwadi or pmmvy.wcd.gov.in", "description": "Register pregnancy and submit MCP card details.", "portal_url": "https://pmmvy.wcd.gov.in"},
        ],
    },
]

# Complete 28 States + 8 Union Territories with official national directory reference & state portal URLs
ALL_INDIA_STATES_UTS = [
    {"name": "Maharashtra", "type": "State", "code": "MH", "portal": "https://www.maharashtra.gov.in", "services_portal": "https://aaplesarkar.mahaonline.gov.in", "coverage": "PRIMARY_CURATED", "notes": "Includes verified Maharashtra state schemes (CMEGP, MahaDBT, Namo Shetkari, Majhi Ladki Bahin) + Central schemes."},
    {"name": "Andhra Pradesh", "type": "State", "code": "AP", "portal": "https://www.ap.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "All Central verified schemes apply; check state portal for AP state schemes."},
    {"name": "Arunachal Pradesh", "type": "State", "code": "AR", "portal": "https://arunachalpradesh.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "All Central verified schemes apply; check state portal for regional schemes."},
    {"name": "Assam", "type": "State", "code": "AS", "portal": "https://assam.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Assam state portal reference."},
    {"name": "Bihar", "type": "State", "code": "BR", "portal": "https://state.bihar.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Bihar state portal reference."},
    {"name": "Chhattisgarh", "type": "State", "code": "CG", "portal": "https://cgstate.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Chhattisgarh state portal reference."},
    {"name": "Goa", "type": "State", "code": "GA", "portal": "https://www.goa.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Goa state portal reference."},
    {"name": "Gujarat", "type": "State", "code": "GJ", "portal": "https://gujaratindia.gov.in", "services_portal": "https://www.digitalgujarat.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Digital Gujarat official service portal."},
    {"name": "Haryana", "type": "State", "code": "HR", "portal": "https://haryana.gov.in", "services_portal": "https://saralharyana.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Antyodaya-SARAL Haryana portal."},
    {"name": "Himachal Pradesh", "type": "State", "code": "HP", "portal": "https://himachal.nic.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + HP official state portal."},
    {"name": "Jharkhand", "type": "State", "code": "JH", "portal": "https://www.jharkhand.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Jharkhand state portal reference."},
    {"name": "Karnataka", "type": "State", "code": "KA", "portal": "https://karnataka.gov.in", "services_portal": "https://sevasindhu.karnataka.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Seva Sindhu Karnataka official portal."},
    {"name": "Kerala", "type": "State", "code": "KL", "portal": "https://kerala.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Kerala state portal reference."},
    {"name": "Madhya Pradesh", "type": "State", "code": "MP", "portal": "https://mp.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + MP state portal reference."},
    {"name": "Manipur", "type": "State", "code": "MN", "portal": "https://manipur.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Manipur state portal reference."},
    {"name": "Meghalaya", "type": "State", "code": "ML", "portal": "https://meghalaya.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Meghalaya state portal reference."},
    {"name": "Mizoram", "type": "State", "code": "MZ", "portal": "https://mizoram.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Mizoram state portal reference."},
    {"name": "Nagaland", "type": "State", "code": "NL", "portal": "https://nagaland.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Nagaland state portal reference."},
    {"name": "Odisha", "type": "State", "code": "OD", "portal": "https://odisha.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Odisha state portal reference."},
    {"name": "Punjab", "type": "State", "code": "PB", "portal": "https://punjab.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Punjab state portal reference."},
    {"name": "Rajasthan", "type": "State", "code": "RJ", "portal": "https://rajasthan.gov.in", "services_portal": "https://sso.rajasthan.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Rajasthan SSO portal reference."},
    {"name": "Sikkim", "type": "State", "code": "SK", "portal": "https://sikkim.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Sikkim state portal reference."},
    {"name": "Tamil Nadu", "type": "State", "code": "TN", "portal": "https://www.tn.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Tamil Nadu official portal."},
    {"name": "Telangana", "type": "State", "code": "TG", "portal": "https://www.telangana.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Telangana state portal."},
    {"name": "Tripura", "type": "State", "code": "TR", "portal": "https://tripura.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Tripura state portal."},
    {"name": "Uttar Pradesh", "type": "State", "code": "UP", "portal": "https://up.gov.in", "services_portal": "https://edistrict.up.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + UP e-District portal."},
    {"name": "Uttarakhand", "type": "State", "code": "UK", "portal": "https://uk.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Uttarakhand state portal."},
    {"name": "West Bengal", "type": "State", "code": "WB", "portal": "https://wb.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + West Bengal official portal."},
    # 8 Union Territories
    {"name": "Andaman and Nicobar Islands", "type": "Union Territory", "code": "AN", "portal": "https://www.andaman.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + UT administration portal."},
    {"name": "Chandigarh", "type": "Union Territory", "code": "CH", "portal": "https://chandigarh.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Chandigarh UT portal."},
    {"name": "Dadra and Nagar Haveli and Daman and Diu", "type": "Union Territory", "code": "DN", "portal": "https://ddd.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + UT administration portal."},
    {"name": "Delhi (NCT)", "type": "Union Territory", "code": "DL", "portal": "https://delhi.gov.in", "services_portal": "https://edistrict.delhigovt.nic.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Delhi e-District official portal."},
    {"name": "Jammu and Kashmir", "type": "Union Territory", "code": "JK", "portal": "https://jk.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + J&K UT portal."},
    {"name": "Ladakh", "type": "Union Territory", "code": "LA", "portal": "https://ladakh.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Ladakh UT portal."},
    {"name": "Lakshadweep", "type": "Union Territory", "code": "LD", "portal": "https://lakshadweep.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Lakshadweep UT portal."},
    {"name": "Puducherry", "type": "Union Territory", "code": "PY", "portal": "https://py.gov.in", "services_portal": "https://services.india.gov.in", "coverage": "CENTRAL_PLUS_PORTAL", "notes": "Central schemes + Puducherry UT portal."},
]

CITIZEN_SERVICES_DATA = [
    {
        "slug": "mh-income-certificate",
        "name": "Income Certificate (Maharashtra)",
        "category": "Certificates",
        "state": "Maharashtra",
        "official_portal": "https://aaplesarkar.mahaonline.gov.in",
        "official_fee_display": "Nominal portal service fee (shown at checkout on Aaple Sarkar)",
        "processing_time_display": "Typically 10-15 working days under Maharashtra RTS Act",
        "required_documents": ["Identity Proof", "Address/Residence Proof", "Salary Slips / ITR / Talathi Income Report", "Self-Declaration Affidavit"],
        "steps": ["Register on aaplesarkar.mahaonline.gov.in", "Select Revenue Department -> Income Certificate", "Upload required proofs & pay nominal official fee", "Download digitally signed certificate with Application ID"],
        "source_url": "https://aaplesarkar.mahaonline.gov.in",
        "verification_status": "VERIFIED",
    },
    {
        "slug": "mh-domicile-certificate",
        "name": "Age, Nationality & Domicile Certificate (Maharashtra)",
        "category": "Certificates",
        "state": "Maharashtra",
        "official_portal": "https://aaplesarkar.mahaonline.gov.in",
        "official_fee_display": "Nominal portal service fee (verify on portal)",
        "processing_time_display": "Typically 10-15 working days (RTS Act)",
        "required_documents": ["Identity Proof", "Residence Proof (Ration Card / Utility Bill)", "Birth Certificate / School Leaving Certificate", "Self-Declaration"],
        "steps": ["Log in to Aaple Sarkar", "Choose Revenue Services -> Age, Nationality and Domicile Certificate", "Submit form, upload scans, and track with Application ID"],
        "source_url": "https://aaplesarkar.mahaonline.gov.in",
        "verification_status": "VERIFIED",
    },
    {
        "slug": "mh-caste-certificate",
        "name": "Caste & Non-Creamy Layer Certificate (Maharashtra)",
        "category": "Certificates",
        "state": "Maharashtra",
        "official_portal": "https://aaplesarkar.mahaonline.gov.in",
        "official_fee_display": "Nominal portal service fee (verify on portal)",
        "processing_time_display": "As notified on Aaple Sarkar RTS timeline",
        "required_documents": ["Identity Proof", "Address Proof", "Blood Relative Caste Evidence / School Leaving Certificate", "Self-Declaration"],
        "steps": ["Log in to Aaple Sarkar", "Choose Caste / Non-Creamy Layer service under Revenue Department", "Upload caste lineage proofs & track online"],
        "source_url": "https://aaplesarkar.mahaonline.gov.in",
        "verification_status": "VERIFIED",
    },
    {
        "slug": "central-rti-online",
        "name": "Right to Information (RTI Online - Central Ministries)",
        "category": "Public Grievance & RTI",
        "state": "All India",
        "official_portal": "https://rtionline.gov.in",
        "official_fee_display": "₹10 (Exempt for BPL cardholders with proof)",
        "processing_time_display": "Statutory RTI response window (confirm on rtionline.gov.in)",
        "required_documents": ["Clear factual information request text", "BPL Certificate (only if claiming fee exemption)"],
        "steps": ["Open rtionline.gov.in", "Click Submit Request", "Select Public Authority / Ministry", "Enter request, pay ₹10 (or attach BPL proof), and save Registration Number"],
        "source_url": "https://rtionline.gov.in",
        "verification_status": "VERIFIED",
    },
    {
        "slug": "central-cpgrams-grievance",
        "name": "CPGRAMS Public Grievance Redressal",
        "category": "Public Grievance & RTI",
        "state": "All India",
        "official_portal": "https://pgportal.gov.in",
        "official_fee_display": "Free (₹0)",
        "processing_time_display": "Tracked directly on pgportal.gov.in",
        "required_documents": ["Department & Issue Description", "Supporting Reference Documents (optional PDF)"],
        "steps": ["Visit pgportal.gov.in", "Sign in and select Ministry/Department", "Submit factual grievance and record registration ID"],
        "source_url": "https://pgportal.gov.in",
        "verification_status": "VERIFIED",
    },
    {
        "slug": "central-udyam-msme-reg",
        "name": "Udyam MSME Registration",
        "category": "Business Registrations",
        "state": "All India",
        "official_portal": "https://udyamregistration.gov.in",
        "official_fee_display": "Free (₹0) — Do not pay middlemen",
        "processing_time_display": "Online registration & e-certificate issuance via official portal",
        "required_documents": ["Proprietor/Enterprise PAN & Aadhaar (for official Udyam portal only)", "Bank IFSC & Account Number", "NIC Business Activity Code"],
        "steps": ["Open udyamregistration.gov.in", "Select enterprise type & verify details", "Fill investment/turnover declaration and download Udyam Certificate free"],
        "source_url": "https://udyamregistration.gov.in",
        "verification_status": "VERIFIED",
    },
]

VERIFIED_HELPLINES = [
    {"category": "Emergency", "name": "National Emergency Response System", "number": "112", "portal": "https://services.india.gov.in", "notes": "Police, Fire, Medical emergency unified helpline (India)."},
    {"category": "Cyber Fraud", "name": "National Cyber Crime Reporting Helpline", "number": "1930", "portal": "https://cybercrime.gov.in", "notes": "Report financial & online scheme scams immediately."},
    {"category": "Women Support", "name": "Women Helpline (All India / Maharashtra)", "number": "181", "portal": "https://ladakibahin.maharashtra.gov.in", "notes": "Women assistance & state women helpline."},
    {"category": "Banking & Insurance", "name": "JanSuraksha National Toll-Free Helpline", "number": "1800-180-1111 / 1800-110-001", "portal": "https://jansuraksha.gov.in", "notes": "For PMJJBY, PMSBY, and social security enquiries."},
    {"category": "MSME & Credit", "name": "JanSamarth Credit Portal", "number": "See portal helpdesk", "portal": "https://www.jansamarth.in", "notes": "Official central credit-linked schemes portal."},
    {"category": "Legal & Grievance", "name": "CPGRAMS Public Grievance Portal", "number": "Online Tracking", "portal": "https://pgportal.gov.in", "notes": "Official Central Public Grievance Redress and Monitoring System."},
]

CURATED_OPEN_DATA_BUDGET = {
    "disclaimer": "JanSeva AI lists official public portals directly without fabricating budget figures or live government dataset statistics.",
    "portals": [
        {"title": "Open Government Data (OGD) Platform India", "authority": "NIC / MeitY", "url": "https://data.gov.in", "category": "Open Datasets", "verification_status": "CURATED_REFERENCE"},
        {"title": "Union Budget Official Portal", "authority": "Ministry of Finance, Government of India", "url": "https://www.indiabudget.gov.in", "category": "Published Budget Documents", "verification_status": "CURATED_REFERENCE"},
        {"title": "National Government Services Portal", "authority": "NIC / MeitY", "url": "https://services.india.gov.in", "category": "All-India Services Directory", "verification_status": "CURATED_REFERENCE"},
        {"title": "myScheme National Platform", "authority": "MeitY / NeGD", "url": "https://www.myscheme.gov.in", "category": "Scheme Repository & Circulars", "verification_status": "CURATED_REFERENCE"},
    ],
}
