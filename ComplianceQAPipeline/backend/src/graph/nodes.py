import json
import os
import logging
import re
from typing import Dict, Any

from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_community.vectorstores import AzureSearch
from langchain_core.messages import SystemMessage, HumanMessage

# import state
from .state import VideoAuditState, ComplianceIssue

# import service
from ..services.video_indexer import VideoIndexerService

# configure the logger
logger = logging.getLogger('brand-guardian')
logging.basicConfig(level=logging.INFO)


# Node 1 : Indexer
def index_video_node(state: VideoAuditState) -> Dict[str, Any]:
    '''
        Download the video from URL
        Uploads to the Azure Video Indexer
        Extracts the insights
    '''

    video_url = state.get('video_url')
    video_id_input = state.get('video_id', 'vid_demo')

    logger.info(f'------[Node:Indexer] Processing : {video_url}')

    local_filename = 'temp_audit_video.mp4'

    try:
        vi_service = VideoIndexerService()

        # Download
        if "youtube.com" in video_url or "youtu.be" in video_url:
            local_path = vi_service.download_youtube_video(video_url, output_path=local_filename)
        else:
            raise Exception('Please provide a valid YouTube URL for this test')

        # Upload — returns azure_video_id (was silently discarded before fix)
        azure_video_id = vi_service.upload_video(local_path, video_name=video_id_input)
        logger.info(f'Upload Success. Azure ID : {azure_video_id}')

        # Cleanup local file AFTER upload, BEFORE polling
        if os.path.exists(local_path):
            os.remove(local_path)

        # Poll until processed
        raw_insights = vi_service.wait_for_processing(azure_video_id)

        # Extract transcript + OCR
        clean_data = vi_service.extract_data(raw_insights)
        logger.info('----[NODE:Indexer] Extraction Completed')
        return clean_data

    except Exception as e:
        logger.error(f'Video Indexer Failed : {e}')
        return {
            # FIX 1: key is "error" (matches VideoAuditState), not "errors"
            "error": [str(e)],
            "final_status": "FAIL",
            "transcript": "",
            "ocr_text": []
        }


# Node 2 : Compliance Auditor
def audio_content_node(state: VideoAuditState) -> Dict[str, Any]:
    '''
        Performs RAG-based compliance audit on transcript + OCR text
    '''

    logger.info('--[Node Auditor] querying knowledge base and LLM')

    transcript = state.get('transcript', '')
    if not transcript:
        logger.warning("No transcript available. Skipping audit.........")
        return {
            "final_status": "FAIL",
            "final_report": "Audit Skipped: video processing failed (No transcript)"
        }

    # Initialize Azure clients
    llm = AzureChatOpenAI(
        azure_deployment=os.getenv('AZURE_OPENAI_CHAT_DEPLOYMENT'),
        openai_api_version=os.getenv('AZURE_OPENAI_API_VERSION'),
        temperature=0
    )

    embeddings = AzureOpenAIEmbeddings(
        azure_deployment=os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT'),
        openai_api_version=os.getenv('AZURE_OPENAI_API_VERSION')
    )

    vector_store = AzureSearch(
        azure_search_endpoint=os.getenv('AZURE_SEARCH_ENDPOINT'),
        azure_search_key=os.getenv('AZURE_SEARCH_API_KEY'),
        index_name=os.getenv('AZURE_SEARCH_INDEX_NAME'),
        embedding_function=embeddings.embed_query
    )

    # RAG Retrieval
    ocr_text = state.get('ocr_text', [])
    # FIX 2: safe string join — ocr_text items may be None
    ocr_joined = ' '.join(t for t in ocr_text if t)
    query_text = f'{transcript} {ocr_joined}'
    docs = vector_store.similarity_search(query_text, k=3)
    retrieved_rules = '\n\n'.join([doc.page_content for doc in docs])

    system_prompt = f'''
        You are a senior brand compliance auditor.
        OFFICIAL REGULATORY RULES:
        {retrieved_rules}

        INSTRUCTIONS:
        1. Analyze the Transcript and OCR text below.
        2. Identify any violations of the Rules.
        3. Return STRICTLY valid JSON in the following format (no markdown, no backticks):
        {{
            "compliance_results": [
                {{
                    "category": "Claim Validation",
                    "severity": "CRITICAL",
                    "description": "Explanation of the violation....."
                }}
            ],
            "status": "FAIL",
            "final_report": "Summary of findings"
        }}

        If no violations are found, set "status" to "PASS" and "compliance_results" to [].
    '''

    user_message = f"""
        VIDEO_METADATA: {state.get('video_metadata', '')}
        TRANSCRIPT: {transcript}
        ON-SCREEN TEXT (OCR): {ocr_text}
    """

    response = None  # FIX 3: define before try so except block can safely reference it
    try:
        response = llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message)
        ])

        content = response.content

        # FIX 4: original regex used .? (matches 0-1 chars) — should be .*? (non-greedy match)
        if "```" in content:
            match = re.search(r"```(?:json)?(.*?)```", content, re.DOTALL)
            if match:
                content = match.group(1)

        audit_data = json.loads(content.strip())

        return {
            "compliance_results": audit_data.get("compliance_results", []),
            "final_status": audit_data.get("status", "FAIL"),
            "final_report": audit_data.get("final_report", "No report generated")
        }

    except Exception as e:
        logger.error(f'System Error in Auditor: {str(e)}')
        logger.error(f'RAW LLM response: {response.content if response else "None"}')
        return {
            "error": [str(e)],
            "final_status": "FAIL"
        }