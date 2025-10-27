"""
Video Generator Service - Complete Implementation
Creates courtroom video from transcript using MoviePy
Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8, 7.9, 7.10, 7.11, 7.12
"""
import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
from google.cloud import firestore, storage
from moviepy.editor import (
    VideoClip, TextClip, CompositeVideoClip, 
    AudioFileClip, concatenate_videoclips
)
from PIL import Image, ImageDraw, ImageFont
import numpy as np

app = FastAPI(title="Video Generator", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

logger = logging.getLogger(__name__)
db = firestore.Client()
storage_client = storage.Client()

class GenerateVideoRequest(BaseModel):
    sessionId: str

def create_courtroom_background(width=1920, height=1080):
    """Create a courtroom-themed background image"""
    img = Image.new('RGB', (width, height), color='#F5F5DC')  # Beige background
    draw = ImageDraw.Draw(img)
    
    # Draw wood paneling effect
    wood_color = '#8B4513'
    draw.rectangle([0, 0, width, 150], fill=wood_color)  # Top panel
    draw.rectangle([0, height-100, width, height], fill=wood_color)  # Bottom panel
    
    # Draw judge's bench
    draw.rectangle([width//2-200, 200, width//2+200, 350], fill='#654321')
    
    # Add title
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
    except:
        font = ImageFont.load_default()
    
    draw.text((width//2, 80), "⚖️ COURTROOM PROCEEDINGS", fill='white', 
              font=font, anchor='mm')
    
    return np.array(img)

def create_message_clip(message: Dict, duration: float = 5.0):
    """Create a video clip for a single message"""
    width, height = 1920, 1080
    
    # Create background
    bg = create_courtroom_background(width, height)
    
    # Create text overlays
    role = message.get('agentRole', 'unknown').upper()
    name = message.get('agentName', 'Agent')
    content = message.get('content', '')
    stage = message.get('stage', '').upper()
    
    # Role colors
    role_colors = {
        'judge': '#8B4513',
        'prosecutor': '#DC143C',
        'defense': '#4169E1',
        'witness': '#228B22',
        'investigator': '#9370DB',
        'accused': '#696969'
    }
    color = role_colors.get(message.get('agentRole', ''), '#000000')
    
    # Create clips
    clips = []
    
    # Background
    bg_clip = VideoClip(lambda t: bg, duration=duration)
    clips.append(bg_clip)
    
    # Stage indicator
    stage_clip = TextClip(
        f"STAGE: {stage}",
        fontsize=40,
        color='white',
        bg_color='#8B4513',
        size=(400, 60)
    ).set_position(('center', 200)).set_duration(duration)
    clips.append(stage_clip)
    
    # Speaker name
    name_clip = TextClip(
        f"{name} ({role})",
        fontsize=50,
        color='white',
        bg_color=color,
        size=(800, 80)
    ).set_position(('center', 400)).set_duration(duration)
    clips.append(name_clip)
    
    # Message content (wrap text)
    words = content.split()
    lines = []
    current_line = []
    for word in words:
        current_line.append(word)
        if len(' '.join(current_line)) > 80:
            lines.append(' '.join(current_line[:-1]))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))
    
    content_text = '\n'.join(lines[:5])  # Max 5 lines
    
    content_clip = TextClip(
        content_text,
        fontsize=35,
        color='black',
        size=(1600, 400),
        method='caption'
    ).set_position(('center', 550)).set_duration(duration)
    clips.append(content_clip)
    
    return CompositeVideoClip(clips, size=(width, height))

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/generate-video")
async def generate_video(request: GenerateVideoRequest):
    """
    Generate courtroom video from transcript
    Requirements: 7.1, 7.2, 7.3, 7.8, 7.12
    """
    video_path = None
    try:
        logger.info(f"Starting video generation for session {request.sessionId}")
        
        # Update status to generating
        db.collection('outputs').document(request.sessionId).set({
            'sessionId': request.sessionId,
            'videoStatus': 'generating',
            'videoProgress': 10
        }, merge=True)
        
        # Get transcript ordered by timestamp
        messages_query = db.collection('messages').where(
            'sessionId', '==', request.sessionId
        ).order_by('timestamp').stream()
        transcript = [msg.to_dict() for msg in messages_query]
        
        if not transcript:
            raise ValueError("No messages found for session")
        
        logger.info(f"Found {len(transcript)} messages")
        
        # Update progress
        db.collection('outputs').document(request.sessionId).update({'videoProgress': 30})
        
        # Create video clips for each message
        clips = []
        for i, message in enumerate(transcript):
            try:
                clip = create_message_clip(message, duration=4.0)
                clips.append(clip)
                
                # Update progress
                progress = 30 + int((i / len(transcript)) * 50)
                db.collection('outputs').document(request.sessionId).update({'videoProgress': progress})
            except Exception as e:
                logger.warning(f"Error creating clip for message {i}: {e}")
                continue
        
        if not clips:
            raise ValueError("No video clips could be created")
        
        logger.info(f"Created {len(clips)} video clips")
        
        # Concatenate all clips
        final_video = concatenate_videoclips(clips, method="compose")
        
        # Write video file
        video_path = f"/tmp/{request.sessionId}.mp4"
        final_video.write_videofile(
            video_path,
            fps=24,
            codec='libx264',
            audio=False,
            preset='ultrafast',
            logger=None
        )
        
        logger.info(f"Video file created at {video_path}")
        
        # Update progress
        db.collection('outputs').document(request.sessionId).update({'videoProgress': 90})
        
        # Upload to Cloud Storage
        bucket_name = os.getenv('GCS_VIDEOS_BUCKET', 'legalmind-videos')
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(f"{request.sessionId}.mp4")
        blob.upload_from_filename(video_path, content_type='video/mp4')
        
        # Make blob publicly readable
        blob.make_public()
        video_url = blob.public_url
        
        logger.info(f"Video uploaded to {video_url}")
        
        # Update outputs
        db.collection('outputs').document(request.sessionId).set({
            'sessionId': request.sessionId,
            'videoUrl': video_url,
            'videoStatus': 'ready',
            'videoProgress': 100,
            'generatedAt': firestore.SERVER_TIMESTAMP
        }, merge=True)
        
        # Cleanup
        if video_path and os.path.exists(video_path):
            os.remove(video_path)
        
        return {
            "sessionId": request.sessionId,
            "videoUrl": video_url,
            "status": "ready"
        }
        
    except Exception as e:
        logger.error(f"Video generation error: {e}", exc_info=True)
        
        # Update status to error
        db.collection('outputs').document(request.sessionId).set({
            'videoStatus': 'error',
            'errorMessage': str(e)
        }, merge=True)
        
        # Cleanup on error
        if video_path and os.path.exists(video_path):
            os.remove(video_path)
        
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8004"))
    uvicorn.run(app, host="0.0.0.0", port=port)
