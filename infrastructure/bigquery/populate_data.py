"""Populate BigQuery with Legal Knowledge Base Data
Requirements: 11
"""
import os
import logging
from google.cloud import bigquery
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def populate_legal_database():
    """Populate BigQuery with comprehensive legal data"""
    project_id = os.getenv('GCP_PROJECT_ID')
    dataset_id = os.getenv('BIGQUERY_DATASET', 'legal_db')
    
    if not project_id:
        raise ValueError("GCP_PROJECT_ID not set")
    
    client = bigquery.Client(project=project_id)
    
    # Create dataset if not exists
    dataset_ref = client.dataset(dataset_id)
    try:
        client.get_dataset(dataset_ref)
        logger.info(f"Dataset {dataset_id} already exists")
    except:
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = "US"
        client.create_dataset(dataset)
        logger.info(f"Created dataset {dataset_id}")
    
    # Populate tables
    populate_ipc_sections(client, dataset_id)
    populate_us_federal_code(client, dataset_id)
    populate_precedents(client, dataset_id)
    populate_evidence_rules(client, dataset_id)
    populate_sentencing_guidelines(client, dataset_id)
    
    logger.info("Legal database population completed")

def populate_ipc_sections(client: bigquery.Client, dataset_id: str):
    """Populate Indian Penal Code sections"""
    table_id = f"{client.project}.{dataset_id}.ipc_sections"
    
    schema = [
        bigquery.SchemaField("section_number", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("title", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("description", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("penalty", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("keywords", "STRING", mode="REPEATED"),
        bigquery.SchemaField("effective_date", "DATE", mode="NULLABLE"),
        bigquery.SchemaField("is_active", "BOOLEAN", mode="REQUIRED"),
    ]
    
    table = bigquery.Table(table_id, schema=schema)
    try:
        client.get_table(table_id)
        logger.info(f"Table {table_id} already exists, deleting...")
        client.delete_table(table_id)
    except:
        pass
    
    table = client.create_table(table)
    logger.info(f"Created table {table_id}")
    
    ipc_data = [
        {
            'section_number': '302',
            'title': 'Murder',
            'description': 'Whoever commits murder shall be punished with death or imprisonment for life, and shall also be liable to fine.',
            'penalty': 'Death or Life Imprisonment',
            'category': 'Offences Affecting Life',
            'keywords': ['murder', 'homicide', 'killing', 'death'],
            'effective_date': '1860-01-01',
            'is_active': True
        },
        {
            'section_number': '304',
            'title': 'Culpable Homicide Not Amounting to Murder',
            'description': 'Whoever commits culpable homicide not amounting to murder shall be punished with imprisonment for life, or imprisonment of either description for a term which may extend to ten years, and shall also be liable to fine.',
            'penalty': 'Life Imprisonment or up to 10 years',
            'category': 'Offences Affecting Life',
            'keywords': ['homicide', 'manslaughter', 'death'],
            'effective_date': '1860-01-01',
            'is_active': True
        },
        {
            'section_number': '323',
            'title': 'Voluntarily Causing Hurt',
            'description': 'Whoever, except in the case provided for by section 334, voluntarily causes hurt, shall be punished with imprisonment of either description for a term which may extend to one year, or with fine which may extend to one thousand rupees, or with both.',
            'penalty': 'Up to 1 year or fine up to Rs. 1000',
            'category': 'Offences Affecting Human Body',
            'keywords': ['assault', 'hurt', 'injury', 'violence'],
            'effective_date': '1860-01-01',
            'is_active': True
        },
        {
            'section_number': '324',
            'title': 'Voluntarily Causing Hurt by Dangerous Weapons',
            'description': 'Whoever, except in the case provided for by section 334, voluntarily causes hurt by means of any instrument for shooting, stabbing or cutting, or any instrument which, used as weapon of offence, is likely to cause death, shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.',
            'penalty': 'Up to 3 years or fine',
            'category': 'Offences Affecting Human Body',
            'keywords': ['assault', 'weapon', 'dangerous', 'injury'],
            'effective_date': '1860-01-01',
            'is_active': True
        },
        {
            'section_number': '376',
            'title': 'Rape',
            'description': 'Whoever commits rape shall be punished with rigorous imprisonment of either description for a term which shall not be less than ten years, but which may extend to imprisonment for life, and shall also be liable to fine.',
            'penalty': 'Minimum 10 years to Life Imprisonment',
            'category': 'Sexual Offences',
            'keywords': ['rape', 'sexual assault', 'sexual violence'],
            'effective_date': '1860-01-01',
            'is_active': True
        },
        {
            'section_number': '379',
            'title': 'Theft',
            'description': 'Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.',
            'penalty': 'Up to 3 years or fine',
            'category': 'Offences Against Property',
            'keywords': ['theft', 'stealing', 'larceny'],
            'effective_date': '1860-01-01',
            'is_active': True
        },
        {
            'section_number': '420',
            'title': 'Cheating',
            'description': 'Whoever cheats and thereby dishonestly induces the person deceived to deliver any property to any person, or to make, alter or destroy the whole or any part of a valuable security, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.',
            'penalty': 'Up to 7 years and fine',
            'category': 'Offences Against Property',
            'keywords': ['cheating', 'fraud', 'deception', 'dishonesty'],
            'effective_date': '1860-01-01',
            'is_active': True
        }
    ]
    
    errors = client.insert_rows_json(table_id, ipc_data)
    if errors:
        logger.error(f"Errors inserting IPC data: {errors}")
    else:
        logger.info(f"Loaded {len(ipc_data)} IPC sections")

def populate_us_federal_code(client: bigquery.Client, dataset_id: str):
    """Populate US Federal Code sections"""
    table_id = f"{client.project}.{dataset_id}.us_federal_code"
    
    schema = [
        bigquery.SchemaField("code_section", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("title", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("description", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("penalty_range", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("keywords", "STRING", mode="REPEATED"),
        bigquery.SchemaField("effective_date", "DATE", mode="NULLABLE"),
        bigquery.SchemaField("is_active", "BOOLEAN", mode="REQUIRED"),
    ]
    
    table = bigquery.Table(table_id, schema=schema)
    try:
        client.get_table(table_id)
        client.delete_table(table_id)
    except:
        pass
    
    table = client.create_table(table)
    logger.info(f"Created table {table_id}")
    
    us_code_data = [
        {
            'code_section': '18 USC 1111',
            'title': 'Murder',
            'description': 'Murder is the unlawful killing of a human being with malice aforethought. Every murder perpetrated by poison, lying in wait, or any other kind of willful, deliberate, malicious, and premeditated killing is murder in the first degree.',
            'penalty_range': 'Death or Life Imprisonment',
            'category': 'Homicide',
            'keywords': ['murder', 'homicide', 'killing', 'first degree'],
            'effective_date': '1948-06-25',
            'is_active': True
        },
        {
            'code_section': '18 USC 1112',
            'title': 'Manslaughter',
            'description': 'Manslaughter is the unlawful killing of a human being without malice. It is of two kinds: Voluntary—Upon a sudden quarrel or heat of passion. Involuntary—In the commission of an unlawful act not amounting to a felony.',
            'penalty_range': '0-15 years',
            'category': 'Homicide',
            'keywords': ['manslaughter', 'homicide', 'killing', 'voluntary', 'involuntary'],
            'effective_date': '1948-06-25',
            'is_active': True
        },
        {
            'code_section': '18 USC 111',
            'title': 'Assaulting Federal Officers',
            'description': 'Whoever forcibly assaults, resists, opposes, impedes, intimidates, or interferes with any person designated in section 1114 of this title while engaged in or on account of the performance of official duties shall be fined or imprisoned not more than 8 years, or both.',
            'penalty_range': '0-8 years',
            'category': 'Assault',
            'keywords': ['assault', 'federal officer', 'resistance', 'interference'],
            'effective_date': '1948-06-25',
            'is_active': True
        },
        {
            'code_section': '18 USC 1341',
            'title': 'Mail Fraud',
            'description': 'Whoever, having devised or intending to devise any scheme or artifice to defraud, or for obtaining money or property by means of false or fraudulent pretenses, representations, or promises, uses the mail for the purpose of executing such scheme or artifice shall be fined or imprisoned not more than 20 years, or both.',
            'penalty_range': '0-20 years',
            'category': 'Fraud',
            'keywords': ['fraud', 'mail fraud', 'scheme', 'deception'],
            'effective_date': '1948-06-25',
            'is_active': True
        }
    ]
    
    errors = client.insert_rows_json(table_id, us_code_data)
    if errors:
        logger.error(f"Errors inserting US Code data: {errors}")
    else:
        logger.info(f"Loaded {len(us_code_data)} US Federal Code sections")

def populate_precedents(client: bigquery.Client, dataset_id: str):
    """Populate legal precedents"""
    table_id = f"{client.project}.{dataset_id}.precedents"
    
    schema = [
        bigquery.SchemaField("case_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("case_name", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("jurisdiction", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("year", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("court", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("summary", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("relevant_sections", "STRING", mode="REPEATED"),
        bigquery.SchemaField("outcome", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("judge_name", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("citation", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("keywords", "STRING", mode="REPEATED"),
    ]
    
    table = bigquery.Table(table_id, schema=schema)
    try:
        client.get_table(table_id)
        client.delete_table(table_id)
    except:
        pass
    
    table = client.create_table(table)
    logger.info(f"Created table {table_id}")
    
    precedents_data = [
        {
            'case_id': 'IND-001',
            'case_name': 'State of Maharashtra v. Ramdas',
            'jurisdiction': 'india',
            'year': 2015,
            'court': 'Supreme Court of India',
            'summary': 'Case involving murder conviction based on circumstantial evidence. Court held that circumstantial evidence must form a complete chain pointing to guilt beyond reasonable doubt.',
            'relevant_sections': ['302', '304'],
            'outcome': 'Conviction upheld',
            'judge_name': 'Justice R.M. Lodha',
            'citation': '(2015) 2 SCC 583',
            'keywords': ['murder', 'circumstantial evidence', 'reasonable doubt']
        },
        {
            'case_id': 'US-001',
            'case_name': 'Miranda v. Arizona',
            'jurisdiction': 'us',
            'year': 1966,
            'court': 'U.S. Supreme Court',
            'summary': 'Established the requirement that law enforcement must inform suspects of their rights before custodial interrogation, including the right to remain silent and the right to an attorney.',
            'relevant_sections': ['18 USC 3501'],
            'outcome': 'Rights established',
            'judge_name': 'Chief Justice Earl Warren',
            'citation': '384 U.S. 436',
            'keywords': ['miranda rights', 'interrogation', 'fifth amendment']
        }
    ]
    
    errors = client.insert_rows_json(table_id, precedents_data)
    if errors:
        logger.error(f"Errors inserting precedents: {errors}")
    else:
        logger.info(f"Loaded {len(precedents_data)} precedents")

def populate_evidence_rules(client: bigquery.Client, dataset_id: str):
    """Populate evidence rules"""
    table_id = f"{client.project}.{dataset_id}.evidence_rules"
    
    schema = [
        bigquery.SchemaField("rule_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("jurisdiction", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("rule_number", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("rule_name", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("description", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("examples", "STRING", mode="REPEATED"),
        bigquery.SchemaField("exceptions", "STRING", mode="REPEATED"),
    ]
    
    table = bigquery.Table(table_id, schema=schema)
    try:
        client.get_table(table_id)
        client.delete_table(table_id)
    except:
        pass
    
    table = client.create_table(table)
    logger.info(f"Created table {table_id}")
    
    evidence_data = [
        {
            'rule_id': 'IEA-001',
            'jurisdiction': 'india',
            'rule_number': '3',
            'rule_name': 'Relevancy of Facts',
            'description': 'A fact is said to be relevant to another when the one is connected with the other in any of the ways referred to in the provisions of this Act relating to the relevancy of facts.',
            'category': 'Relevancy',
            'examples': ['Facts showing motive', 'Facts showing opportunity'],
            'exceptions': ['Facts too remote', 'Facts showing character']
        },
        {
            'rule_id': 'FRE-001',
            'jurisdiction': 'us',
            'rule_number': '401',
            'rule_name': 'Test for Relevant Evidence',
            'description': 'Evidence is relevant if it has any tendency to make a fact more or less probable than it would be without the evidence, and the fact is of consequence in determining the action.',
            'category': 'Relevancy',
            'examples': ['Direct evidence', 'Circumstantial evidence'],
            'exceptions': ['Prejudicial evidence', 'Confusing evidence']
        }
    ]
    
    errors = client.insert_rows_json(table_id, evidence_data)
    if errors:
        logger.error(f"Errors inserting evidence rules: {errors}")
    else:
        logger.info(f"Loaded {len(evidence_data)} evidence rules")

def populate_sentencing_guidelines(client: bigquery.Client, dataset_id: str):
    """Populate sentencing guidelines"""
    table_id = f"{client.project}.{dataset_id}.sentencing_guidelines"
    
    schema = [
        bigquery.SchemaField("guideline_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("jurisdiction", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("offense_type", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("min_sentence", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("max_sentence", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("factors", "STRING", mode="REPEATED"),
        bigquery.SchemaField("aggravating_factors", "STRING", mode="REPEATED"),
        bigquery.SchemaField("mitigating_factors", "STRING", mode="REPEATED"),
    ]
    
    table = bigquery.Table(table_id, schema=schema)
    try:
        client.get_table(table_id)
        client.delete_table(table_id)
    except:
        pass
    
    table = client.create_table(table)
    logger.info(f"Created table {table_id}")
    
    guidelines_data = [
        {
            'guideline_id': 'IND-SG-001',
            'jurisdiction': 'india',
            'offense_type': 'Murder',
            'min_sentence': 'Life Imprisonment',
            'max_sentence': 'Death',
            'factors': ['Premeditation', 'Brutality', 'Victim vulnerability'],
            'aggravating_factors': ['Extreme cruelty', 'Multiple victims'],
            'mitigating_factors': ['Provocation', 'Mental illness', 'First offense']
        },
        {
            'guideline_id': 'US-SG-001',
            'jurisdiction': 'us',
            'offense_type': 'Murder',
            'min_sentence': 'Life Imprisonment',
            'max_sentence': 'Death',
            'factors': ['Premeditation', 'Victim characteristics'],
            'aggravating_factors': ['Multiple victims', 'Torture'],
            'mitigating_factors': ['Mental impairment', 'Duress']
        }
    ]
    
    errors = client.insert_rows_json(table_id, guidelines_data)
    if errors:
        logger.error(f"Errors inserting sentencing guidelines: {errors}")
    else:
        logger.info(f"Loaded {len(guidelines_data)} sentencing guidelines")

if __name__ == "__main__":
    populate_legal_database()
