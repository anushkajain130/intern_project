# 16/12/2025: APN reviewed by: ANK
# 19/12/2025: APN reviewed by: AAT : Field validation added for text inputs
from typing import Literal, List, Optional
from pydantic import BaseModel, field_validator
from datetime import date
# ==================== COMPANY BASICS ====================

# Form Options
from typing import Literal

# Form Options
INDUSTRY_OPTIONS = {
    "Consumer Good": [
        "Appliance Manufacturing",
        "Apparel, Accessories & Footwear",
        "Building Products & Furnishings",
        "E-commerce",
        "Household & Personal Products",
        "Multiline and Specialty Retailers & Distributors",
    ],
    "Extractives & Minerals Processing": [
        "Oil & Gas - Midstream",
        "Oil & Gas - Services",
    ],
    "Financial": [
        "Asset Management & Custody Activities",
        "Commercial Banks",
        "Consumer Finance",
        "Insurance",
        "Investment Banking & Brokerage",
        "Mortgage Finance",
        "Security & Commodity Exchanges",
    ],
    "Food & Beverage Sector": [
        "Agricultural Products",
        "Alcoholic Beverages",
        "Food Retailers & Distributors",
        "Meat, Poultry & Dairy",
        "Non-Alcoholic Beverages",
        "Processed Foods",
        "Restaurants",
        "Tobacco",
    ],
    "Health Care": [
        "Biotechnology & Pharmaceuticals",
        "Drug Retailers",
        "Health Care Delivery",
        "Health Care Distributors",
        "Managed Care",
        "Medical Equipment & Supplies",
    ],
    "Infrastructure": [
        "Electric Utilities & Power Generators",
        "Engineering & Construction Services",
        "Gas Utilities & Distributors",
        "Home Builders",
        "Real Estate",
        "Real Estate Services",
        "Waste Management",
        "Water Utilities & Services",
    ],
    "Renewable Resources & Alternative Energy": [
        "Biofuels",
        "Forestry Management",
        "Fuel Cells & Industrial Batteries",
        "Pulp & Paper Products",
        "Solar Technology & Project Developers",
        "Wind Technology & Project Developers",
    ],
    "Resource Transformation": [
        "Aerospace & Defence",
        "Chemicals",
        "Containers & Packaging",
        "Electrical & Electronic Equipment",
        "Industrial Machinery & Goods",
    ],
    "Services": [
        "Advertising & Marketing",
        "Casinos & Gaming",
        "Education",
        "Hotels & Lodging",
        "Leisure Facilities",
        "Media & Entertainment",
        "Professional & Commercial Services",
    ],
    "Technology & Communications": [
        "Electronic Manufacturing Services & Original Design Manufacturing",
        "Hardware",
        "Internet Media & Services",
        "Semiconductors",
        "Software & IT Services",
        "Telecommunication Services",
    ],
    "Transportation": [
        "Air Freight & Logistics",
        "Airlines",
        "Auto Parts",
        "Automobiles",
        "Car Rental & Leasing",
        "Cruise Lines",
        "Marine Transportation",
        "Road Transportation",
        "Rail Transportation",
    ],
}

# Industry Literal (Updated to match the new sub-industries)
IndustryLiteral = Literal[
    # Consumer Good
    "Appliance Manufacturing",
    "Apparel, Accessories & Footwear",
    "Building Products & Furnishings",
    "E-commerce",
    "Household & Personal Products",
    "Multiline and Specialty Retailers & Distributors",
    # Extractives & Minerals Processing
    "Oil & Gas - Midstream",
    "Oil & Gas - Services",
    # Financial
    "Asset Management & Custody Activities",
    "Commercial Banks",
    "Consumer Finance",
    "Insurance",
    "Investment Banking & Brokerage",
    "Mortgage Finance",
    "Security & Commodity Exchanges",
    # Food & Beverage Sector
    "Agricultural Products",
    "Alcoholic Beverages",
    "Food Retailers & Distributors",
    "Meat, Poultry & Dairy",
    "Non-Alcoholic Beverages",
    "Processed Foods",
    "Restaurants",
    "Tobacco",
    # Health Care
    "Biotechnology & Pharmaceuticals",
    "Drug Retailers",
    "Health Care Delivery",
    "Health Care Distributors",
    "Managed Care",
    "Medical Equipment & Supplies",
    # Infrastructure
    "Electric Utilities & Power Generators",
    "Engineering & Construction Services",
    "Gas Utilities & Distributors",
    "Home Builders",
    "Real Estate",
    "Real Estate Services",
    "Waste Management",
    "Water Utilities & Services",
    # Renewable Resources & Alternative Energy
    "Biofuels",
    "Forestry Management",
    "Fuel Cells & Industrial Batteries",
    "Pulp & Paper Products",
    "Solar Technology & Project Developers",
    "Wind Technology & Project Developers",
    # Resource Transformation
    "Aerospace & Defence",
    "Chemicals",
    "Containers & Packaging",
    "Electrical & Electronic Equipment",
    "Industrial Machinery & Goods",
    # Services
    "Advertising & Marketing",
    "Casinos & Gaming",
    "Education",
    "Hotels & Lodging",
    "Leisure Facilities",
    "Media & Entertainment",
    "Professional & Commercial Services",
    # Technology & Communications
    "Electronic Manufacturing Services & Original Design Manufacturing",
    "Hardware",
    "Internet Media & Services",
    "Semiconductors",
    "Software & IT Services",
    "Telecommunication Services",
    # Transportation
    "Air Freight & Logistics",
    "Airlines",
    "Auto Parts",
    "Automobiles",
    "Car Rental & Leasing",
    "Cruise Lines",
    "Marine Transportation",
    "Road Transportation",
    "Rail Transportation",
]

HeadquartersLiteral = Literal[
    "Afghanistan",
    "Albania",
    "Algeria",
    "Andorra",
    "Angola",
    "Antigua and Barbuda",
    "Bangladesh",
    "Belarus",
    "Belgium",
    "Belize",
    "Benin",
    "Bhutan",
    "Bolivia",
    "Bosnia and Herzegovina",
    "Botswana",
    "Brazil",
    "Brunei",
    "Bulgaria",
    "Burkina Faso",
    "Burundi",
    "Cambodia",
    "Cameroon",
    "Canada",
    "Cape Verde",
    "Central African Republic",
    "Chad",
    "Chile",
    "China",
    "Colombia",
    "Comoros",
    "Costa Rica",
    "Croatia",
    "Cuba",
    "Cyprus",
    "Czech Republic (Czechia)",
    "Democratic Republic of the Congo",
    "Denmark",
    "Djibouti",
    "Dominica",
    "Dominican Republic",
    "East Timor",
    "Ecuador",
    "Egypt",
    "El Salvador",
    "Equatorial Guinea",
    "Eritrea",
    "Estonia",
    "Eswatini",
    "Ethiopia",
    "Fiji",
    "Finland",
    "France",
    "Gabon",
    "Georgia",
    "Germany",
    "Ghana",
    "Greece",
    "Grenada",
    "Guatemala",
    "Guinea",
    "Guinea-Bissau",
    "Guyana",
    "Haiti",
    "Honduras",
    "Hungary",
    "Iceland",
    "India",
    "Indonesia",
    "Iran",
    "Iraq",
    "Ireland",
    "Israel",
    "Italy",
    "Ivory Coast",
    "Jamaica",
    "Japan",
    "Jordan",
    "Kazakhstan",
    "Kenya",
    "Kiribati",
    "Kuwait",
    "Kyrgyzstan",
    "Laos",
    "Latvia",
    "Lebanon",
    "Lesotho",
    "Liberia",
    "Libya",
    "Liechtenstein",
    "Lithuania",
    "Luxembourg",
    "Madagascar",
    "Malawi",
    "Malaysia",
    "Maldives",
    "Mali",
    "Malta",
    "Marshall Islands",
    "Mauritania",
    "Mauritius",
    "Mexico",
    "Moldova",
    "Monaco",
    "Mongolia",
    "Montenegro",
    "Morocco",
    "Mozambique",
    "Myanmar",
    "Namibia",
    "Nauru",
    "Nepal",
    "Netherlands",
    "New Zealand",
    "Nicaragua",
    "Niger",
    "Nigeria",
    "North Korea",
    "North Macedonia",
    "Norway",
    "Oman",
    "Pakistan",
    "Palau",
    "Palestine",
    "Panama",
    "Papua New Guinea",
    "Paraguay",
    "Peru",
    "Philippines",
    "Poland",
    "Portugal",
    "Qatar",
    "Republic of the Congo",
    "Romania",
    "Russia",
    "Rwanda",
    "Saint Kitts and Nevis",
    "Saint Lucia",
    "Saint Vincent and the Grenadines",
    "Samoa",
    "San Marino",
    "Saudi Arabia",
    "Senegal",
    "Serbia",
    "Seychelles",
    "Sierra Leone",
    "Singapore",
    "Slovakia",
    "Slovenia",
    "Solomon Islands",
    "Somalia",
    "South Africa",
    "South Korea",
    "South Sudan",
    "Spain",
    "Sri Lanka",
    "Sudan",
    "Suriname",
    "Sweden",
    "Switzerland",
    "Syria",
    "São Tomé and Príncipe",
    "Tajikistan",
    "Tanzania",
    "Thailand",
    "The Bahamas",
    "The Gambia",
    "Togo",
    "Tonga",
    "Trinidad and Tobago",
    "Tunisia",
    "Turkmenistan",
    "Tuvalu",
    "Türkiye",
    "Uganda",
    "Ukraine",
    "United Arab Emirates",
    "United Kingdom",
    "United States",
    "Uruguay",
    "Uzbekistan",
    "Vanuatu",
    "Vatican City",
    "Venezuela",
    "Vietnam",
    "Yemen",
    "Zambia",
    "Zimbabwe",
    "the Federated States of Micronesia",
]

EmployeeCountLiteral = Literal[
    "1-10",
    "10-100",
    "100-1000",
    "1000+",
]

RoleLiteral = Literal[
    "Analyst",
    "Manager",
    "Consultant",
]

# form submission
class CompanyBasicsCreate(BaseModel):
    """Schema for creating company basics"""
    company_name: str
    industry: IndustryLiteral
    headquarters_location: HeadquartersLiteral
    employee_count: EmployeeCountLiteral
    user_role_title: RoleLiteral
    reporting_period_starts_from: date
    @field_validator('company_name')
    @classmethod
    def validate_company_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("Company name cannot be empty")
        return v.strip() if v else v

class CompanyBasicsResponse(BaseModel):
    """Schema for company basics response"""
    companyBasicsId: str
    userId: str
    company_name: str
    industry: str
    headquarters_location: str
    employee_count: str
    user_role_title: str
    reporting_period_starts_from: date
    created_at: int
    updated_at: int
    
    class Config:
        from_attributes = True

class CompanyBasicsUpdate(BaseModel):
    """Schema for patching company basics (all fields are optional)"""
    company_name: Optional[str] = None
    industry: Optional[IndustryLiteral] = None
    headquarters_location: Optional[HeadquartersLiteral] = None
    employee_count: Optional[EmployeeCountLiteral] = None
    user_role_title: Optional[RoleLiteral] = None
    reporting_period_starts_from: Optional[date] = None
    @field_validator('company_name')
    @classmethod
    def validate_company_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("Company name cannot be empty")
        return v.strip() if v else v

# ==================== ESG Intent & Drivers ====================

# Questions Options

esgIandDQuestion1 = Literal[
    "Meet regulations (e.g., CSRD, SEC, BRSR)",
    "Win customers",
    "Strengthen brand",
    "Improve employee engagement",
    "Reduce risks & costs",
    "Attract investors financing",
    "Other",
]

class ESGIntentCreate(BaseModel):
    """Schema for creating ESG intent"""
    primary_driver: esgIandDQuestion1
    primary_driver_detail: Optional[str] = None
    desired_outcome: str
    @field_validator('primary_driver_detail')
    @classmethod
    def validate_driver_detail(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return v.strip()

    @field_validator('desired_outcome')
    @classmethod
    def validate_desired_outcome(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Desired outcome cannot be empty")
        return v.strip()

class ESGIntentResponse(BaseModel):
    """Schema for ESG intent response"""
    esgIntentId: str
    userId: str
    primary_driver: str
    primary_driver_detail: Optional[str]
    desired_outcome: str
    created_at: int
    updated_at: int
    
    class Config:
        from_attributes = True

class ESGIntentUpdate(BaseModel):
    """Schema for patching ESG intent (all fields are optional)"""
    primary_driver: Optional[esgIandDQuestion1] = None
    primary_driver_detail: Optional[str] = None
    desired_outcome: Optional[str] = None
    @field_validator('primary_driver_detail')
    @classmethod
    def validate_driver_detail(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return v.strip()

    @field_validator('desired_outcome')
    @classmethod
    def validate_desired_outcome(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            if not v.strip():
                raise ValueError("Desired outcome cannot be empty")
            return v.strip()
        return v

# ==================== Current Maturity ====================

# Questions Options

CMQuestion1 = Literal[
    "Yes",
    "No",
]

CMQuestion2 = Literal[
    "Yes",
    "No",
]

CMQuestion3 = Literal[
    "Yes - Dedicated ESG team",
    "Yes - Shared ESG responsibility",
    "Partially - Split across departments",
    "No - External consultants",
    "No - Responsibilities undefined"
]

CMQuestion4 = Literal[
    "Just starting",
    "Some efforts, no structure",
    "Structured but basic ",
    "Strategic and proactive"
]


class ESGMaturityCreate(BaseModel):
    """Schema for creating ESG maturity"""
    has_published_reports: CMQuestion1
    tracks_esg_data: CMQuestion2
    responsible_person_type: CMQuestion3
    program_maturity_rating: CMQuestion4

class ESGMaturityResponse(BaseModel):
    """Schema for ESG maturity response"""
    esgMaturityId: str
    userId: str
    has_published_reports: str
    tracks_esg_data: str
    responsible_person_type: str
    program_maturity_rating: str
    created_at: int
    updated_at: int
    
    class Config:
        from_attributes = True

class ESGMaturityUpdate(BaseModel):
    """Schema for patching ESG maturity (all fields are optional)"""
    has_published_reports: Optional[CMQuestion1] = None
    tracks_esg_data: Optional[CMQuestion2] = None
    responsible_person_type: Optional[CMQuestion3] = None
    program_maturity_rating: Optional[CMQuestion4] = None