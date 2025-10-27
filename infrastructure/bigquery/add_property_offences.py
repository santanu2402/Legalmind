"""Add property offences to BigQuery"""
import os
from google.cloud import bigquery

def add_property_offences():
    project_id = os.getenv('GCP_PROJECT_ID', 'santanu-hackathon')
    dataset_id = 'legal_db'
    client = bigquery.Client(project=project_id)
    table_id = f"{project_id}.{dataset_id}.ipc_sections"
    
    property_offences = [
        {'section_number': '378', 'title': 'Theft', 'description': 'Whoever, intending to take dishonestly any moveable property out of the possession of any person without that person\'s consent, moves that property in order to such taking, is said to commit theft.', 'penalty': 'Up to 3 years or fine', 'category': 'Offences Against Property', 'keywords': ['theft', 'stealing', 'dishonest'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '380', 'title': 'Theft in Dwelling House', 'description': 'Whoever commits theft in any building, tent or vessel, which building, tent or vessel is used as a human dwelling, or used for the custody of property, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.', 'penalty': 'Up to 7 years and fine', 'category': 'Offences Against Property', 'keywords': ['theft', 'dwelling', 'burglary'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '381', 'title': 'Theft by Clerk or Servant', 'description': 'Whoever, being a clerk or servant, or being employed in the capacity of a clerk or servant, commits theft in respect of any property in the possession of his master or employer, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.', 'penalty': 'Up to 7 years and fine', 'category': 'Offences Against Property', 'keywords': ['theft', 'servant', 'employee'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '382', 'title': 'Theft After Preparation for Causing Death', 'description': 'Whoever commits theft, having made preparation for causing death, or hurt, or restraint, or fear of death, or of hurt, or of restraint, to any person, in order to the committing of such theft, or in order to the effecting of his escape after the committing of such theft, or in order to the retaining of property taken by such theft, shall be punished with rigorous imprisonment for a term which may extend to ten years, and shall also be liable to fine.', 'penalty': 'Up to 10 years rigorous imprisonment', 'category': 'Offences Against Property', 'keywords': ['theft', 'violence', 'preparation'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '392', 'title': 'Robbery', 'description': 'Whoever commits robbery shall be punished with rigorous imprisonment for a term which may extend to ten years, and shall also be liable to fine; and, if the robbery be committed on the highway between sunset and sunrise, the imprisonment may be extended to fourteen years.', 'penalty': 'Up to 10 years or 14 years', 'category': 'Offences Against Property', 'keywords': ['robbery', 'theft', 'force'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '395', 'title': 'Dacoity', 'description': 'Whoever commits dacoity shall be punished with imprisonment for life, or with rigorous imprisonment for a term which may extend to ten years, and shall also be liable to fine.', 'penalty': 'Life Imprisonment or up to 10 years', 'category': 'Offences Against Property', 'keywords': ['dacoity', 'gang robbery'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '396', 'title': 'Dacoity with Murder', 'description': 'If any one of five or more persons, who are conjointly committing dacoity, commits murder in so committing dacoity, every one of those persons shall be punished with death, or imprisonment for life, or rigorous imprisonment for a term which may extend to ten years, and shall also be liable to fine.', 'penalty': 'Death or Life Imprisonment', 'category': 'Offences Against Property', 'keywords': ['dacoity', 'murder', 'gang'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '403', 'title': 'Dishonest Misappropriation of Property', 'description': 'Whoever dishonestly misappropriates or converts to his own use any movable property, shall be punished with imprisonment of either description for a term which may extend to two years, or with fine, or with both.', 'penalty': 'Up to 2 years or fine', 'category': 'Offences Against Property', 'keywords': ['misappropriation', 'dishonest', 'property'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '405', 'title': 'Criminal Breach of Trust', 'description': 'Whoever, being in any manner entrusted with property, or with any dominion over property, dishonestly misappropriates or converts to his own use that property, or dishonestly uses or disposes of that property in violation of any direction of law prescribing the mode in which such trust is to be discharged, or of any legal contract, express or implied, which he has made touching the discharge of such trust, or willfully suffers any other person so to do, commits "criminal breach of trust".', 'penalty': 'Up to 3 years or fine', 'category': 'Offences Against Property', 'keywords': ['breach of trust', 'embezzlement', 'dishonest'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '406', 'title': 'Punishment for Criminal Breach of Trust', 'description': 'Whoever commits criminal breach of trust shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.', 'penalty': 'Up to 3 years or fine', 'category': 'Offences Against Property', 'keywords': ['breach of trust', 'punishment'], 'effective_date': '1860-01-01', 'is_active': True},
    ]
    
    errors = client.insert_rows_json(table_id, property_offences)
    if errors:
        print(f"Errors: {errors}")
    else:
        print(f"✅ Added {len(property_offences)} property offence sections")

if __name__ == "__main__":
    add_property_offences()
