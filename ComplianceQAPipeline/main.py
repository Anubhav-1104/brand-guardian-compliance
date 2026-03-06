'''
    Main Execution Entry point for Compliance QA Pipeline
'''

import uuid
import json
import logging
from pathlib import Path
from pprint import pprint

# ── Load .env from the same folder as this file, regardless of working directory
env_path = Path(__file__).parent / '.env'
from dotenv import load_dotenv
load_dotenv()

from backend.src.graph.workflow import app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger('brand_guardian-runner')


def run_cli_simulation():
    '''
    Simulates the video compliance audit request
    '''

    session_id = str(uuid.uuid4())
    logger.info(f'Starting Audit Session {session_id}')

    initial_inputs = {
        'video_url': 'https://youtu.be/dT7S75eYhcQ',
        'video_id': f'vid_{session_id[:8]}',
        'compliance_results': [],
        'error': []
    }

    print('\n--------------------Initializing Workflow--------------------')
    print(f'Input Payload : {json.dumps(initial_inputs, indent=2)}')

    try:
        final_state = app.invoke(initial_inputs)
        print('\n----------------------Workflow execution Completed------------------------')

        print('\n Compliance Audit Report')
        print(f"Video ID : {final_state.get('video_id')}")
        print(f"Status : {final_state.get('final_status')}")

        print('\n [VIOLATIONS DETECTED]')
        results = final_state.get('compliance_results', [])

        if results:
            for issue in results:
                print(f"- [{issue.get('severity')}] [{issue.get('category')}] : [{issue.get('description')}]")
        else:
            print('No Violations Detected')

        print('\n [FINAL SUMMARY]')
        print(f"{final_state.get('final_report')}")

    except Exception as e:
        logger.error(f'Workflow Execution Failed : {str(e)}')
        raise e


if __name__ == "__main__":
    run_cli_simulation()