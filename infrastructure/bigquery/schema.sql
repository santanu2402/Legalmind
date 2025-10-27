-- BigQuery Legal Knowledge Base Schema
-- Dataset: legal_db

-- Indian Penal Code Sections Table
CREATE TABLE IF NOT EXISTS `legal_db.ipc_sections` (
  section_number STRING NOT NULL,
  title STRING NOT NULL,
  description STRING NOT NULL,
  penalty STRING,
  category STRING,
  keywords ARRAY<STRING>,
  effective_date DATE,
  amended_date DATE,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(created_at)
CLUSTER BY category, section_number
OPTIONS(
  description="Indian Penal Code sections with penalties and descriptions"
);

-- U.S. Federal Criminal Code Table
CREATE TABLE IF NOT EXISTS `legal_db.us_federal_code` (
  code_section STRING NOT NULL,
  title STRING NOT NULL,
  description STRING NOT NULL,
  penalty_range STRING,
  category STRING,
  keywords ARRAY<STRING>,
  effective_date DATE,
  amended_date DATE,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(created_at)
CLUSTER BY category, code_section
OPTIONS(
  description="U.S. Federal Criminal Code sections with penalties"
);

-- Legal Precedents Table
CREATE TABLE IF NOT EXISTS `legal_db.precedents` (
  case_id STRING NOT NULL,
  case_name STRING NOT NULL,
  jurisdiction STRING NOT NULL,
  year INT64,
  court STRING,
  summary STRING,
  relevant_sections ARRAY<STRING>,
  outcome STRING,
  judge_name STRING,
  citation STRING,
  keywords ARRAY<STRING>,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY RANGE_BUCKET(year, GENERATE_ARRAY(1800, 2100, 10))
CLUSTER BY jurisdiction, year
OPTIONS(
  description="Legal precedents and case law from India and USA"
);

-- Evidence Admissibility Rules Table
CREATE TABLE IF NOT EXISTS `legal_db.evidence_rules` (
  rule_id STRING NOT NULL,
  jurisdiction STRING NOT NULL,
  rule_number STRING,
  rule_name STRING NOT NULL,
  description STRING NOT NULL,
  category STRING,
  examples ARRAY<STRING>,
  exceptions ARRAY<STRING>,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
CLUSTER BY jurisdiction, category
OPTIONS(
  description="Evidence admissibility rules for Indian Evidence Act and U.S. Federal Rules of Evidence"
);

-- Sentencing Guidelines Table
CREATE TABLE IF NOT EXISTS `legal_db.sentencing_guidelines` (
  guideline_id STRING NOT NULL,
  jurisdiction STRING NOT NULL,
  offense_type STRING NOT NULL,
  min_sentence STRING,
  max_sentence STRING,
  factors ARRAY<STRING>,
  aggravating_factors ARRAY<STRING>,
  mitigating_factors ARRAY<STRING>,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
CLUSTER BY jurisdiction, offense_type
OPTIONS(
  description="Sentencing guidelines for various offenses"
);

-- Create views for easier querying

-- View: Active IPC Sections
CREATE OR REPLACE VIEW `legal_db.active_ipc_sections` AS
SELECT 
  section_number,
  title,
  description,
  penalty,
  category,
  keywords
FROM `legal_db.ipc_sections`
WHERE is_active = TRUE
ORDER BY section_number;

-- View: Active US Federal Code
CREATE OR REPLACE VIEW `legal_db.active_us_code` AS
SELECT 
  code_section,
  title,
  description,
  penalty_range,
  category,
  keywords
FROM `legal_db.us_federal_code`
WHERE is_active = TRUE
ORDER BY code_section;

-- View: Recent Precedents (last 50 years)
CREATE OR REPLACE VIEW `legal_db.recent_precedents` AS
SELECT 
  case_id,
  case_name,
  jurisdiction,
  year,
  court,
  summary,
  relevant_sections,
  outcome,
  citation
FROM `legal_db.precedents`
WHERE year >= EXTRACT(YEAR FROM CURRENT_DATE()) - 50
ORDER BY year DESC, jurisdiction;
