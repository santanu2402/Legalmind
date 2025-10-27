"""Report Generator Service - Complete Implementation"""
import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from google.cloud import firestore, storage
from datetime import datetime

app = FastAPI(title="Report Generator", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

logger = logging.getLogger(__name__)
db = firestore.Client()
storage_client = storage.Client()

class GenerateReportRequest(BaseModel):
    sessionId: str

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/generate-report")
async def generate_report(request: GenerateReportRequest):
    """
    Generate comprehensive PDF case report
    Requirements: 8.1, 8.2, 8.3, 8.4, 8.5
    """
    try:
        # Get all data
        case_doc = db.collection('parsed_cases').document(request.sessionId).get()
        case_data = case_doc.to_dict() if case_doc.exists else {}
        
        session_doc = db.collection('sessions').document(request.sessionId).get()
        session_data = session_doc.to_dict() if session_doc.exists else {}
        
        # Get messages ordered by timestamp
        messages_query = db.collection('messages').where('sessionId', '==', request.sessionId).order_by('timestamp').stream()
        transcript = [msg.to_dict() for msg in messages_query]
        
        # Get roles
        roles_query = db.collection('roles').where('sessionId', '==', request.sessionId).stream()
        roles = [role.to_dict() for role in roles_query]
        
        dynamic_query = db.collection('dynamic_agent_allocations').where('sessionId', '==', request.sessionId).stream()
        dynamic_roles = [role.to_dict() for role in dynamic_query]
        
        # Generate PDF
        pdf_path = f"/tmp/{request.sessionId}_report.pdf"
        doc = SimpleDocTemplate(pdf_path, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        # Custom styles
        styles = getSampleStyleSheet()
        
        # Judicial theme colors
        judicial_color = HexColor('#8B4513')  # Courtroom wood
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=24,
            textColor=judicial_color,
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading1_style = ParagraphStyle(
            'CustomHeading1',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=judicial_color,
            spaceAfter=12,
            spaceBefore=12
        )
        
        heading2_style = ParagraphStyle(
            'CustomHeading2',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=judicial_color,
            spaceAfter=10
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        )
        
        story = []
        
        # COVER PAGE
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph("⚖️", title_style))
        story.append(Paragraph("LegalMind Case Report", title_style))
        story.append(Paragraph("AI-Powered Judicial Courtroom Simulation", styles['Normal']))
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(f"<b>Session ID:</b> {request.sessionId}", body_style))
        story.append(Paragraph(f"<b>Generated:</b> {datetime.utcnow().strftime('%B %d, %Y at %H:%M UTC')}", body_style))
        story.append(Paragraph(f"<b>Jurisdiction:</b> {session_data.get('jurisdiction', 'N/A').upper()}", body_style))
        story.append(PageBreak())
        
        # CASE SUMMARY
        story.append(Paragraph("Case Summary", heading1_style))
        story.append(Spacer(1, 12))
        
        entities = case_data.get('entities', {})
        charges = case_data.get('charges', [])
        evidence = case_data.get('evidence', [])
        case_type = case_data.get('caseType', 'Unknown')
        
        story.append(Paragraph(f"<b>Case Type:</b> {case_type.title()}", body_style))
        story.append(Paragraph(f"<b>Charges:</b> {', '.join(charges) if charges else 'None specified'}", body_style))
        story.append(Spacer(1, 12))
        
        # Parties Involved
        story.append(Paragraph("Parties Involved", heading2_style))
        if entities.get('accused'):
            story.append(Paragraph(f"<b>Accused:</b> {', '.join(entities['accused'])}", body_style))
        if entities.get('victims'):
            story.append(Paragraph(f"<b>Victim(s):</b> {', '.join(entities['victims'])}", body_style))
        if entities.get('witnesses'):
            story.append(Paragraph(f"<b>Witness(es):</b> {', '.join(entities['witnesses'])}", body_style))
        story.append(Spacer(1, 12))
        
        # EVIDENCE OVERVIEW
        story.append(Paragraph("Evidence Overview", heading1_style))
        if evidence:
            for i, ev in enumerate(evidence, 1):
                story.append(Paragraph(f"{i}. {ev}", body_style))
        else:
            story.append(Paragraph("No evidence items documented.", body_style))
        story.append(Spacer(1, 12))
        
        # TIMELINE
        timeline = case_data.get('timeline', [])
        if timeline:
            story.append(Paragraph("Timeline of Events", heading1_style))
            for event in timeline:
                story.append(Paragraph(f"<b>{event.get('date', 'Unknown date')}:</b> {event.get('event', '')}", body_style))
            story.append(Spacer(1, 12))
        
        story.append(PageBreak())
        
        # COURTROOM PARTICIPANTS
        story.append(Paragraph("Courtroom Participants", heading1_style))
        story.append(Spacer(1, 12))
        
        story.append(Paragraph("Fixed Core Agents", heading2_style))
        for role in roles:
            story.append(Paragraph(f"<b>{role.get('roleType', '').title()}:</b> {role.get('name', 'Unknown')}", body_style))
            story.append(Paragraph(f"<i>Context: {role.get('context', 'N/A')}</i>", body_style))
            story.append(Spacer(1, 6))
        
        if dynamic_roles:
            story.append(Paragraph("Dynamic Agents", heading2_style))
            for role in dynamic_roles:
                story.append(Paragraph(f"<b>{role.get('roleType', '').title()}:</b> {role.get('name', 'Unknown')}", body_style))
                story.append(Paragraph(f"<i>Context: {role.get('context', 'N/A')}</i>", body_style))
                story.append(Spacer(1, 6))
        
        story.append(PageBreak())
        
        # COURTROOM TRANSCRIPT
        story.append(Paragraph("Complete Courtroom Transcript", heading1_style))
        story.append(Spacer(1, 12))
        
        current_stage = None
        for msg in transcript:
            stage = msg.get('stage', 'unknown')
            if stage != current_stage:
                current_stage = stage
                story.append(Spacer(1, 12))
                story.append(Paragraph(f"— {stage.upper().replace('_', ' ')} —", heading2_style))
                story.append(Spacer(1, 6))
            
            agent_name = msg.get('agentName', 'Unknown')
            agent_role = msg.get('agentRole', 'unknown')
            content = msg.get('content', '')
            tone = msg.get('tone', 'neutral')
            emotion = msg.get('emotion', 'calm')
            
            story.append(Paragraph(f"<b>{agent_name} ({agent_role}):</b>", body_style))
            story.append(Paragraph(content, body_style))
            story.append(Paragraph(f"<i>[Tone: {tone}, Emotion: {emotion}]</i>", styles['Normal']))
            story.append(Spacer(1, 8))
            
            # Add legal citations if present
            if msg.get('legalCitations'):
                story.append(Paragraph("<b>Legal Citations:</b>", body_style))
                for citation in msg['legalCitations']:
                    story.append(Paragraph(
                        f"• {citation.get('jurisdiction', '').upper()} - {citation.get('section', '')}: {citation.get('description', '')}",
                        body_style
                    ))
                story.append(Spacer(1, 6))
        
        story.append(PageBreak())
        
        # VERDICT ANALYSIS
        verdict_messages = [msg for msg in transcript if msg.get('stage') == 'verdict']
        if verdict_messages:
            story.append(Paragraph("Verdict and Legal Analysis", heading1_style))
            story.append(Spacer(1, 12))
            
            for verdict_msg in verdict_messages:
                story.append(Paragraph(verdict_msg.get('content', ''), body_style))
                
                if verdict_msg.get('legalCitations'):
                    story.append(Spacer(1, 12))
                    story.append(Paragraph("<b>Legal References Cited:</b>", heading2_style))
                    for citation in verdict_msg['legalCitations']:
                        story.append(Paragraph(
                            f"<b>{citation.get('section', '')}:</b> {citation.get('description', '')}",
                            body_style
                        ))
        
        # Build PDF
        doc.build(story)
        logger.info(f"PDF generated at {pdf_path}")
        
        # Upload to Cloud Storage
        bucket_name = os.getenv('GCS_REPORTS_BUCKET', 'legalmind-reports')
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(f"{request.sessionId}.pdf")
        blob.upload_from_filename(pdf_path)
        
        # Make blob publicly readable
        blob.make_public()
        pdf_url = blob.public_url
        
        logger.info(f"PDF uploaded to {pdf_url}")
        
        # Update outputs
        db.collection('outputs').document(request.sessionId).set({
            'sessionId': request.sessionId,
            'pdfUrl': pdf_url,
            'pdfStatus': 'ready',
            'pdfProgress': 100,
            'generatedAt': firestore.SERVER_TIMESTAMP
        }, merge=True)
        
        # Update session status
        db.collection('sessions').document(request.sessionId).update({
            'status': 'COMPLETED',
            'updatedAt': firestore.SERVER_TIMESTAMP
        })
        
        # Cleanup
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        
        return {"sessionId": request.sessionId, "pdfUrl": pdf_url, "status": "ready"}
        
    except Exception as e:
        logger.error(f"Report generation error: {e}", exc_info=True)
        db.collection('outputs').document(request.sessionId).set({
            'pdfStatus': 'error',
            'errorMessage': str(e)
        }, merge=True)
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8005"))
    uvicorn.run(app, host="0.0.0.0", port=port)
