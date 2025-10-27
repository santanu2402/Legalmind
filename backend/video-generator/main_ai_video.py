"""
AI-Powered Video Generator using Veo 3 and Gemini 2.5 Flash
Creates cinematic 8-second courtroom verdict videos with:
- Judge delivering final verdict
- Professional courtroom setting
- Quota-optimized (single API call)
"""
import os
import logging
import time
import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google.cloud import firestore, storage
from google import genai
from google.genai import types

app = FastAPI(title="AI Video Generator", version="3.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

logger = logging.getLogger(__name__)
db = firestore.Client()
storage_client = storage.Client()

# Initialize google-genai client with API key
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    logger.error("❌ GEMINI_API_KEY not set!")
    raise ValueError("GEMINI_API_KEY environment variable is required")

client = genai.Client(api_key=GEMINI_API_KEY)
logger.info("✅ google-genai client initialized")

class GenerateVideoRequest(BaseModel):
    sessionId: str

async def generate_case_summary(case_data):
    """Use Gemini 2.5 Flash to create a concise case summary"""
    try:
        logger.info("📝 Generating case summary with Gemini 2.5 Flash...")
        
        case_text = f"""
Case Type: {case_data.get('caseType', 'Unknown')}
Charges: {', '.join(case_data.get('charges', ['Unknown']))}
Parties: {', '.join(case_data.get('parties', ['Unknown']))}
Facts: {case_data.get('facts', 'No facts available')}
"""
        
        prompt = f"""Summarize this legal case in 2-3 dramatic sentences suitable for a courtroom video intro.
Make it engaging and cinematic, like a TV legal drama narrator would say.

{case_text}

Summary (2-3 sentences):"""
        
        # Non-blocking API call
        response = await asyncio.to_thread(
            client.models.generate_content,
            model='gemini-2.5-flash',
            contents=prompt
        )
        
        summary = response.text.strip()
        logger.info(f"✅ Case summary: {summary[:100]}...")
        return summary
        
    except Exception as e:
        logger.error(f"Case summary generation error: {e}")
        return "A complex legal case unfolds in the courtroom today."

async def condense_dialogue(messages):
    """Use Gemini 2.5 Flash to condense dialogue for video"""
    try:
        logger.info("📝 Condensing dialogue with Gemini 2.5 Flash...")
        
        # Build dialogue text
        dialogue_text = ""
        for msg in messages[:15]:  # Use up to 15 messages
            role = msg.get('agentRole', 'unknown')
            name = msg.get('agentName', 'Speaker')
            content = msg.get('content', '')
            dialogue_text += f"{role.upper()} ({name}): {content}\n\n"
        
        prompt = f"""Condense this courtroom dialogue into 5-6 key exchanges for a 1-minute video.
CRITICAL: Must include the final verdict/judgment at the end.
Structure: Opening → Key Arguments → VERDICT (mandatory)
Each exchange should be 1-2 sentences, spoken at efficient pace.

Original Dialogue:
{dialogue_text}

Condensed Dialogue (5-6 exchanges, MUST end with verdict):"""
        
        # Non-blocking API call
        response = await asyncio.to_thread(
            client.models.generate_content,
            model='gemini-2.5-flash',
            contents=prompt
        )
        
        condensed = response.text.strip()
        logger.info(f"✅ Dialogue condensed: {len(condensed)} chars")
        return condensed
        
    except Exception as e:
        logger.error(f"Dialogue condensing error: {e}")
        # Fallback: use first few messages
        return "\n".join([f"{msg.get('agentName', 'Speaker')}: {msg.get('content', '')[:100]}" 
                         for msg in messages[:5]])

# REMOVED: Imagen 4 background generation (unused - Veo generates from text prompt)

def create_enhanced_video_prompt(case_summary, condensed_dialogue, case_data):
    """Create an enhanced 1-minute video prompt with all details"""
    
    case_type = case_data.get('caseType', 'criminal')
    
    prompt = f"""Create a cinematic, photorealistic 1-MINUTE (60 seconds) courtroom simulation video with EFFICIENT PACING to fit all key moments:

=== PART 1: OPENING (0:00-0:05) ===
Quick establishing shot: Wide angle of grand professional courtroom
- Wood-paneled walls, elevated judge's bench, neutral international style
- NO flags, NO country symbols, NO text overlays
- Fast zoom to judge's bench (5 seconds only)

=== PART 2: KEY ARGUMENTS (0:05-0:45) ===

SETTING:
- Grand professional judicial courtroom (neutral, international style)
- Judge in black robes at elevated bench
- Prosecutor in dark suit at prosecution table (left)
- Defense attorney in navy suit at defense table (right)
- Bailiff standing near judge
- Gallery seating with observers in background
- Warm overhead lighting creating dramatic shadows
- Professional courtroom sounds (subtle ambient)
- NO flags, NO country-specific symbols, NO text overlays

CHARACTERS & DIALOGUE:
{condensed_dialogue}

CAMERA WORK:
- Dynamic movements between speakers
- Close-ups on faces during emotional moments
- Medium shots showing body language and gestures
- Wide shots establishing courtroom layout
- Smooth professional transitions
- Documentary-style cinematography
- Occasional reaction shots of other parties

VISUAL STYLE:
- Photorealistic 3D rendering
- Cinematic color grading (warm tones, high contrast)
- Depth of field effects
- Realistic lighting and shadows
- Professional courtroom atmosphere
- Serious, dramatic tone
- Legal drama TV show quality

CHARACTER ANIMATIONS:
- Natural facial expressions matching dialogue emotion
- Professional body language and gestures
- Realistic eye contact and reactions
- Appropriate courtroom decorum
- Subtle movements (adjusting papers, leaning forward, etc.)

AUDIO & VISUAL RULES:
- Clear, professional dialogue delivery
- Appropriate pacing with dramatic pauses
- Ambient courtroom sounds (very subtle)
- Emotional inflection matching content
- Professional courtroom acoustics
- NO TEXT OVERLAYS of any kind
- NO SUBTITLES or captions
- NO on-screen text
- Pure visual storytelling only

=== PART 3: VERDICT & CLOSING (0:45-1:00) ===
CRITICAL: Must include the final verdict/judgment
- Judge delivers final ruling (10 seconds)
- Gavel strike marking decision
- Reactions from prosecutor and defense
- Final wide shot of courtroom (3 seconds)
- Fade to black (NO text overlays, NO subtitles)

PACING REQUIREMENTS:
- Speak at natural but efficient pace
- No long pauses between speakers
- Smooth, quick transitions between shots
- Ensure ALL key moments fit within 60 seconds
- MUST include complete verdict at end
- Prioritize: Opening → Arguments → VERDICT (most important)

TECHNICAL SPECS:
- Duration: 1 minute (60 seconds)
- Resolution: 720p HD
- Aspect Ratio: 16:9
- Style: Legal drama, documentary realism
- Quality: High-end TV production

The video should feel like a scene from a premium legal drama series (Law & Order, The Good Wife, Suits style) with realistic character animations, professional cinematography, and compelling visual storytelling that captures the gravity and drama of a real courtroom proceeding."""

    return prompt

def poll_veo_operation(operation):
    """Poll long-running operation until complete"""
    logger.info(f"⏳ Polling operation: {operation.name if hasattr(operation, 'name') else 'unknown'}")
    start_time = time.time()
    max_wait = 600  # 10 minutes per clip
    
    while not operation.done and time.time() - start_time < max_wait:
        time.sleep(20)
        
        # Get updated operation status
        operation = client.operations.get(operation)
        
        elapsed = int(time.time() - start_time)
        logger.info(f"⏱️  Polling... ({elapsed}s elapsed)")
    
    if operation.done:
        if hasattr(operation, 'error') and operation.error:
            raise Exception(f"Operation failed: {operation.error.message}")
        
        if operation.response and operation.response.generated_videos:
            elapsed = int(time.time() - start_time)
            logger.info(f"✅ Operation complete in {elapsed}s")
            return operation.response.generated_videos[0]
        else:
            raise Exception("No video in operation response")
    else:
        raise Exception(f"Operation timeout after {max_wait}s")

async def extract_key_debate_moments(condensed_dialogue):
    """Use Gemini 2.5 Flash to extract 4 most important debate moments"""
    try:
        logger.info("🔍 Extracting 4 key debate moments from dialogue...")
        
        prompt = f"""From this courtroom dialogue, extract the 4 MOST IMPORTANT and DRAMATIC moments.
Focus on: plot twists, key evidence reveals, emotional peaks, critical arguments.
Each moment should be 1-2 sentences suitable for an 8-second video clip.

Dialogue:
{condensed_dialogue}

Extract exactly 4 moments in this format:
1. [Moment description]
2. [Moment description]
3. [Moment description]
4. [Moment description]"""
        
        # Non-blocking API call
        response = await asyncio.to_thread(
            client.models.generate_content,
            model='gemini-2.5-flash',
            contents=prompt
        )
        
        key_moments = response.text.strip()
        logger.info(f"✅ Key moments extracted: {key_moments[:200]}...")
        return key_moments
        
    except Exception as e:
        logger.error(f"Key moments extraction error: {e}")
        # Fallback to generic moments
        return """1. Prosecutor presents critical evidence
2. Defense challenges witness credibility
3. Dramatic cross-examination moment
4. Final arguments clash"""

async def generate_video_veo3_single(prompt, condensed_dialogue, session_id):
    """Generate single 8-second video showing judge's verdict using Veo 3.1 Fast
    
    Simplified to use only 1 API call to avoid quota issues
    """
    try:
        logger.info("🎬 Starting Veo 3.1 SINGLE clip video generation (8 seconds)...")
        
        db.collection('outputs').document(session_id).update({
            'videoProgress': 10,
            'videoStatus': 'generating'
        })
        
        # Create focused verdict prompt
        verdict_prompt = f"""Create a cinematic, photorealistic 8-SECOND courtroom verdict video:

SCENE: Professional courtroom (neutral, international style)
- Judge in black robes at elevated bench
- Wood-paneled walls, professional lighting
- Prosecutor and defense attorney visible at their tables
- NO flags, NO country symbols, NO text overlays

ACTION:
Judge delivers the final verdict with authority and gravitas.
Based on the case: {condensed_dialogue[:500]}

VERDICT DELIVERY:
- Judge speaks clearly and authoritatively
- Strikes gavel to mark the decision
- Brief reactions from prosecutor and defense attorney
- Professional courtroom atmosphere

VISUAL STYLE:
- Photorealistic 3D rendering
- Cinematic color grading
- Professional courtroom lighting
- Legal drama TV show quality (Law & Order style)
- Serious, dramatic tone

TECHNICAL:
- Duration: 8 seconds
- Resolution: 720p HD
- Aspect Ratio: 16:9
- NO text overlays or subtitles
- Pure visual storytelling"""
        
        logger.info("🎬 Generating single verdict clip (8s)...")
        
        # Non-blocking API call
        operation = await asyncio.to_thread(
            client.models.generate_videos,
            model="veo-3.1-fast-generate-preview",
            prompt=verdict_prompt,
            config=types.GenerateVideosConfig(
                aspect_ratio="16:9",
                resolution="720p",
            )
        )
        
        db.collection('outputs').document(session_id).update({
            'videoProgress': 30,
            'videoStatus': 'generating'
        })
        
        # Poll for completion (already wrapped in asyncio.to_thread)
        video_result = await asyncio.to_thread(poll_veo_operation, operation)
        
        logger.info("✅ Verdict clip generated successfully!")
        
        db.collection('outputs').document(session_id).update({
            'videoProgress': 70,
            'videoStatus': 'downloading'
        })
        
        # Download video (non-blocking)
        logger.info("💾 Downloading verdict video...")
        await asyncio.to_thread(client.files.download, file=video_result.video)
        
        temp_path = f"/tmp/{session_id}_veo3_verdict.mp4"
        await asyncio.to_thread(video_result.video.save, temp_path)
        
        with open(temp_path, 'rb') as f:
            video_data = f.read()
        
        file_size = len(video_data) / 1024 / 1024
        logger.info(f"💾 Final video: {file_size:.2f} MB (8s)")
        
        os.remove(temp_path)
        
        db.collection('outputs').document(session_id).update({
            'videoProgress': 90,
            'videoStatus': 'uploading'
        })
        
        return video_data
        
    except Exception as e:
        logger.error(f"Veo 3.1 single clip generation error: {e}", exc_info=True)
        return None

# Note: generate_video_veo3_chained is now called directly with condensed_dialogue parameter

@app.get("/health")
async def health():
    return {"status": "healthy", "generator": "AI-powered (Veo 3 + Imagen 4 + Gemini 2.5)", "version": "3.0.0"}

@app.post("/generate-video")
async def generate_video(request: GenerateVideoRequest):
    """
    Generate cinematic 1-minute AI video using Veo 3, Imagen 4, and Gemini 2.5 Flash
    """
    try:
        logger.info(f"🎬 Starting enhanced AI video generation for session {request.sessionId}")
        
        # Initialize outputs document
        db.collection('outputs').document(request.sessionId).set({
            'sessionId': request.sessionId,
            'videoStatus': 'generating',
            'videoProgress': 0
        }, merge=True)
        
        # Get case data
        case_doc = db.collection('parsed_cases').document(request.sessionId).get()
        case_data = case_doc.to_dict() if case_doc.exists else {}
        
        # Get messages
        messages_query = db.collection('messages').where('sessionId', '==', request.sessionId).order_by('timestamp').stream()
        transcript = [msg.to_dict() for msg in messages_query]
        
        if not transcript:
            raise ValueError("No messages found for this session")
        
        logger.info(f"📝 Found {len(transcript)} messages")
        
        # Update progress
        db.collection('outputs').document(request.sessionId).update({'videoProgress': 5})
        
        # Step 1: Generate case summary with Gemini 2.5 Flash
        logger.info("Step 1: Generating case summary...")
        case_summary = await generate_case_summary(case_data)
        
        # Step 2: Condense dialogue with Gemini 2.5 Flash
        logger.info("Step 2: Condensing dialogue...")
        condensed_dialogue = await condense_dialogue(transcript)
        
        # Update progress
        db.collection('outputs').document(request.sessionId).update({'videoProgress': 10})
        
        # Step 3: Create enhanced video prompt
        logger.info("Step 3: Creating enhanced 1-minute video prompt...")
        video_prompt = create_enhanced_video_prompt(case_summary, condensed_dialogue, case_data)
        
        logger.info(f"✅ Enhanced prompt created ({len(video_prompt)} chars)")
        
        # Step 4: Generate 8-second verdict video with Veo 3
        logger.info("Step 4: Generating 8-second verdict video with Veo 3...")
        video_data = await generate_video_veo3_single(video_prompt, condensed_dialogue, request.sessionId)
        
        if not video_data:
            raise ValueError("Video generation failed - no video data returned")
        
        # Update progress
        db.collection('outputs').document(request.sessionId).update({'videoProgress': 90})
        
        # Step 5: Save video to Cloud Storage
        logger.info("Step 5: Uploading video to Cloud Storage...")
        
        bucket_name = os.getenv('GCS_VIDEOS_BUCKET', 'legalmind-videos')
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(f"{request.sessionId}.mp4")
        
        # Upload video data
        blob.upload_from_string(
            video_data,
            content_type='video/mp4'
        )
        
        # Make publicly accessible
        blob.make_public()
        video_url = blob.public_url
        
        logger.info(f"✅ Video uploaded: {video_url}")
        
        # Update outputs
        db.collection('outputs').document(request.sessionId).set({
            'sessionId': request.sessionId,
            'videoUrl': video_url,
            'videoStatus': 'ready',
            'videoProgress': 100,
            'generatedAt': firestore.SERVER_TIMESTAMP,
            'generator': 'veo-3-verdict',
            'quality': 'cinematic-8sec',
            'duration': '8-seconds',
            'features': ['verdict-only', 'single-clip', 'quota-optimized']
        }, merge=True)
        
        logger.info("🎉 Enhanced 1-minute AI video generation complete!")
        
        return {
            "sessionId": request.sessionId,
            "videoUrl": video_url,
            "status": "ready",
            "generator": "veo-3-verdict",
            "quality": "cinematic-8sec",
            "duration": "8-seconds"
        }
        
    except Exception as e:
        logger.error(f"Video generation error: {e}", exc_info=True)
        
        # Update error status
        db.collection('outputs').document(request.sessionId).set({
            'videoStatus': 'error',
            'videoProgress': 0,
            'errorMessage': str(e)
        }, merge=True)
        
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8004"))
    uvicorn.run(app, host="0.0.0.0", port=port)
