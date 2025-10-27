#!/bin/bash
# Verify all laws in BigQuery

echo "🔍 Verifying Legal Database Population"
echo "======================================"
echo ""

PROJECT_ID=${GCP_PROJECT_ID:-santanu-hackathon}
DATASET=legal_db

echo "📊 Counting IPC Sections by Category..."
bq query --use_legacy_sql=false --format=pretty \
  "SELECT category, COUNT(*) as count 
   FROM \`${PROJECT_ID}.${DATASET}.ipc_sections\` 
   GROUP BY category 
   ORDER BY count DESC"

echo ""
echo "📊 Total IPC Sections..."
bq query --use_legacy_sql=false \
  "SELECT COUNT(*) as total_ipc_sections 
   FROM \`${PROJECT_ID}.${DATASET}.ipc_sections\`"

echo ""
echo "📊 Total US Federal Code Sections..."
bq query --use_legacy_sql=false \
  "SELECT COUNT(*) as total_us_sections 
   FROM \`${PROJECT_ID}.${DATASET}.us_federal_code\`"

echo ""
echo "📊 Sample Traffic Laws..."
bq query --use_legacy_sql=false --format=pretty --max_rows=5 \
  "SELECT section_number, title, penalty 
   FROM \`${PROJECT_ID}.${DATASET}.ipc_sections\` 
   WHERE category = 'Traffic Offences' 
   ORDER BY section_number 
   LIMIT 5"

echo ""
echo "📊 Sample Marriage Laws..."
bq query --use_legacy_sql=false --format=pretty --max_rows=5 \
  "SELECT section_number, title, penalty 
   FROM \`${PROJECT_ID}.${DATASET}.ipc_sections\` 
   WHERE category = 'Offences Relating to Marriage' 
   ORDER BY section_number 
   LIMIT 5"

echo ""
echo "✅ Verification Complete!"
