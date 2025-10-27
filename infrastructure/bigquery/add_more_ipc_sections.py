"""Add comprehensive IPC sections to BigQuery"""
import os
from google.cloud import bigquery

def add_more_ipc_sections():
    project_id = os.getenv('GCP_PROJECT_ID', 'santanu-hackathon')
    dataset_id = 'legal_db'
    client = bigquery.Client(project=project_id)
    table_id = f"{project_id}.{dataset_id}.ipc_sections"
    
    # Comprehensive IPC sections
    more_ipc_data = [
        # Offences Against the State
        {'section_number': '121', 'title': 'Waging War Against Government', 'description': 'Whoever wages war against the Government of India, or attempts to wage such war, or abets the waging of such war, shall be punished with death, or imprisonment for life, and shall also be liable to fine.', 'penalty': 'Death or Life Imprisonment', 'category': 'Offences Against State', 'keywords': ['treason', 'war', 'sedition'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '124A', 'title': 'Sedition', 'description': 'Whoever by words, either spoken or written, or by signs, or by visible representation, or otherwise, brings or attempts to bring into hatred or contempt, or excites or attempts to excite disaffection towards the Government established by law shall be punished with imprisonment for life, to which fine may be added, or with imprisonment which may extend to three years, to which fine may be added, or with fine.', 'penalty': 'Life Imprisonment or up to 3 years', 'category': 'Offences Against State', 'keywords': ['sedition', 'disaffection', 'government'], 'effective_date': '1860-01-01', 'is_active': True},
        
        # Offences Affecting Life
        {'section_number': '299', 'title': 'Culpable Homicide', 'description': 'Whoever causes death by doing an act with the intention of causing death, or with the intention of causing such bodily injury as is likely to cause death, or with the knowledge that he is likely by such act to cause death, commits the offence of culpable homicide.', 'penalty': 'As per sections 300-304', 'category': 'Offences Affecting Life', 'keywords': ['homicide', 'death', 'killing'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '300', 'title': 'Murder', 'description': 'Except in the cases hereinafter excepted, culpable homicide is murder if the act by which the death is caused is done with the intention of causing death, or with the intention of causing such bodily injury as the offender knows to be likely to cause the death of the person to whom the harm is caused.', 'penalty': 'Death or Life Imprisonment', 'category': 'Offences Affecting Life', 'keywords': ['murder', 'homicide', 'death'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '301', 'title': 'Culpable Homicide by Causing Death of Person Other Than Person Whose Death Was Intended', 'description': 'If a person, by doing anything which he intends or knows to be likely to cause death, commits culpable homicide by causing the death of any person, whose death he neither intends nor knows himself to be likely to cause, the culpable homicide committed by the offender is of the description of which it would have been if he had caused the death of the person whose death he intended or knew himself to be likely to cause.', 'penalty': 'As per sections 299-304', 'category': 'Offences Affecting Life', 'keywords': ['homicide', 'transferred intent'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '303', 'title': 'Murder by Life-Convict', 'description': 'Whoever, being under sentence of imprisonment for life, commits murder, shall be punished with death.', 'penalty': 'Death', 'category': 'Offences Affecting Life', 'keywords': ['murder', 'life convict'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '304A', 'title': 'Causing Death by Negligence', 'description': 'Whoever causes the death of any person by doing any rash or negligent act not amounting to culpable homicide, shall be punished with imprisonment of either description for a term which may extend to two years, or with fine, or with both.', 'penalty': 'Up to 2 years or fine', 'category': 'Offences Affecting Life', 'keywords': ['negligence', 'death', 'rash act'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '304B', 'title': 'Dowry Death', 'description': 'Where the death of a woman is caused by any burns or bodily injury or occurs otherwise than under normal circumstances within seven years of her marriage and it is shown that soon before her death she was subjected to cruelty or harassment by her husband or any relative of her husband for, or in connection with, any demand for dowry, such death shall be called "dowry death", and such husband or relative shall be deemed to have caused her death.', 'penalty': 'Minimum 7 years to Life Imprisonment', 'category': 'Offences Affecting Life', 'keywords': ['dowry', 'death', 'harassment'], 'effective_date': '1986-11-19', 'is_active': True},
        
        # Offences Affecting Human Body
        {'section_number': '307', 'title': 'Attempt to Murder', 'description': 'Whoever does any act with such intention or knowledge, and under such circumstances that, if he by that act caused death, he would be guilty of murder, shall be punished with imprisonment of either description for a term which may extend to ten years, and shall also be liable to fine; and if hurt is caused to any person by such act, the offender shall be liable either to imprisonment for life, or to such punishment as is hereinbefore mentioned.', 'penalty': 'Up to 10 years or Life Imprisonment', 'category': 'Offences Affecting Human Body', 'keywords': ['attempt', 'murder', 'assault'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '308', 'title': 'Attempt to Commit Culpable Homicide', 'description': 'Whoever does any act with such intention or knowledge and under such circumstances that, if he by that act caused death, he would be guilty of culpable homicide not amounting to murder, shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both; and, if hurt is caused to any person by such act, shall be punished with imprisonment of either description for a term which may extend to seven years, or with fine, or with both.', 'penalty': 'Up to 3 years or 7 years if hurt caused', 'category': 'Offences Affecting Human Body', 'keywords': ['attempt', 'homicide'], 'effective_date': '1860-01-01', 'is_active': True},
    ]
    
    errors = client.insert_rows_json(table_id, more_ipc_data)
    if errors:
        print(f"Errors: {errors}")
    else:
        print(f"✅ Added {len(more_ipc_data)} more IPC sections")

if __name__ == "__main__":
    add_more_ipc_sections()
