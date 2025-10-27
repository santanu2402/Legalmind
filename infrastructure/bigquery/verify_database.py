"""Verify BigQuery legal database population"""
import os
from google.cloud import bigquery

def verify_database():
    project_id = os.getenv('GCP_PROJECT_ID', 'santanu-hackathon')
    dataset_id = 'legal_db'
    client = bigquery.Client(project=project_id)
    
    print("🔍 Verifying Legal Database Population")
    print("=" * 50)
    
    # Check IPC sections
    ipc_query = f"""
    SELECT 
        COUNT(*) as total,
        COUNT(DISTINCT category) as categories
    FROM `{project_id}.{dataset_id}.ipc_sections`
    """
    ipc_result = list(client.query(ipc_query).result())[0]
    print(f"\n✅ IPC Sections: {ipc_result.total}")
    print(f"   Categories: {ipc_result.categories}")
    
    # Check US Federal Code
    us_query = f"""
    SELECT 
        COUNT(*) as total,
        COUNT(DISTINCT category) as categories
    FROM `{project_id}.{dataset_id}.us_federal_code`
    """
    us_result = list(client.query(us_query).result())[0]
    print(f"\n✅ US Federal Code: {us_result.total}")
    print(f"   Categories: {us_result.categories}")
    
    # Category breakdown for IPC
    print(f"\n📊 IPC Category Breakdown:")
    cat_query = f"""
    SELECT category, COUNT(*) as count
    FROM `{project_id}.{dataset_id}.ipc_sections`
    GROUP BY category
    ORDER BY count DESC
    """
    for row in client.query(cat_query).result():
        print(f"   {row.category}: {row.count}")
    
    # Category breakdown for US
    print(f"\n📊 US Federal Code Category Breakdown:")
    us_cat_query = f"""
    SELECT category, COUNT(*) as count
    FROM `{project_id}.{dataset_id}.us_federal_code`
    GROUP BY category
    ORDER BY count DESC
    """
    for row in client.query(us_cat_query).result():
        print(f"   {row.category}: {row.count}")
    
    # Total
    total = ipc_result.total + us_result.total
    print(f"\n" + "=" * 50)
    print(f"🎉 TOTAL LEGAL PROVISIONS: {total}")
    print("=" * 50)

if __name__ == "__main__":
    verify_database()
