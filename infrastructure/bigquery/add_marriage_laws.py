"""Add marriage and relationship laws to BigQuery"""
import os
from google.cloud import bigquery

def add_marriage_laws():
    project_id = os.getenv('GCP_PROJECT_ID', 'santanu-hackathon')
    dataset_id = 'legal_db'
    client = bigquery.Client(project=project_id)
    table_id = f"{project_id}.{dataset_id}.ipc_sections"
    
    marriage_laws = [
        {'section_number': '493', 'title': 'Cohabitation Caused by Deceit', 'description': 'Every man who by deceit causes any woman who is not lawfully married to him to believe that she is lawfully married to him and to cohabit or have sexual intercourse with him in that belief, shall be punished with imprisonment of either description for a term which may extend to ten years, and shall also be liable to fine.', 'penalty': 'Up to 10 years and fine', 'category': 'Offences Relating to Marriage', 'keywords': ['deceit', 'cohabitation', 'false marriage'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '494', 'title': 'Marrying Again During Lifetime of Husband or Wife', 'description': 'Whoever, having a husband or wife living, marries in any case in which such marriage is void by reason of its taking place during the life of such husband or wife, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.', 'penalty': 'Up to 7 years and fine', 'category': 'Offences Relating to Marriage', 'keywords': ['bigamy', 'polygamy', 'second marriage'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '495', 'title': 'Same Offence with Concealment of Former Marriage', 'description': 'Whoever commits the offence defined in the last preceding section having concealed from the person with whom the subsequent marriage is contracted, the fact of the former marriage, shall be punished with imprisonment of either description for a term which may extend to ten years, and shall also be liable to fine.', 'penalty': 'Up to 10 years and fine', 'category': 'Offences Relating to Marriage', 'keywords': ['bigamy', 'concealment', 'fraud'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '496', 'title': 'Marriage Ceremony Fraudulently Gone Through', 'description': 'Whoever, dishonestly or with a fraudulent intention, goes through the ceremony of being married, knowing that he is not thereby lawfully married, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.', 'penalty': 'Up to 7 years and fine', 'category': 'Offences Relating to Marriage', 'keywords': ['fraudulent marriage', 'fake marriage', 'dishonesty'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '497', 'title': 'Adultery', 'description': 'Whoever has sexual intercourse with a person who is and whom he knows or has reason to believe to be the wife of another man, without the consent or connivance of that man, such sexual intercourse not amounting to the offence of rape, is guilty of the offence of adultery.', 'penalty': 'Up to 5 years or fine', 'category': 'Offences Relating to Marriage', 'keywords': ['adultery', 'extramarital', 'infidelity'], 'effective_date': '1860-01-01', 'is_active': False},
        {'section_number': '498', 'title': 'Enticing or Taking Away Married Woman', 'description': 'Whoever takes or entices away any woman who is and whom he knows or has reason to believe to be the wife of any other man, from that man, or from any person having the care of her on behalf of that man, with intent that she may have illicit intercourse with any person, or conceals or detains with that intent any such woman, shall be punished with imprisonment of either description for a term which may extend to two years, or with fine, or with both.', 'penalty': 'Up to 2 years or fine', 'category': 'Offences Relating to Marriage', 'keywords': ['enticement', 'abduction', 'married woman'], 'effective_date': '1860-01-01', 'is_active': True},
        {'section_number': '498A', 'title': 'Cruelty by Husband or Relatives', 'description': 'Whoever, being the husband or the relative of the husband of a woman, subjects such woman to cruelty shall be punished with imprisonment for a term which may extend to three years and shall also be liable to fine. Cruelty means any willful conduct which is of such a nature as is likely to drive the woman to commit suicide or to cause grave injury or danger to life, limb or health of the woman; or harassment of the woman where such harassment is with a view to coercing her or any person related to her to meet any unlawful demand for any property or valuable security or is on account of failure by her or any person related to her to meet such demand.', 'penalty': 'Up to 3 years and fine', 'category': 'Offences Relating to Marriage', 'keywords': ['cruelty', 'domestic violence', 'harassment', 'dowry'], 'effective_date': '1983-12-25', 'is_active': True},
    ]
    
    errors = client.insert_rows_json(table_id, marriage_laws)
    if errors:
        print(f"Errors: {errors}")
    else:
        print(f"✅ Added {len(marriage_laws)} marriage/relationship law sections")

if __name__ == "__main__":
    add_marriage_laws()
