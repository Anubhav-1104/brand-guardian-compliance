
import operator
from typing import Annotated , List , Optional , Any , Dict , TypedDict


# define the schema for a single Compliance resuklt
# Error Report
class ComplianceIssue(TypedDict):
    category :str
    description:str
    severity :str
    timestamp:Optional[str]


# define the global graph state
# this defines the state that gets passed around in the agentic workflow
class VideoAuditState(TypedDict):
    '''
        Defines the data schema for langgraph execution content
        Main Container : holds all the info about the audit
        right from the initial URL to the final report 
    '''
    # Input parameter
    video_url:str
    video_id:str

    # ingestion and extraction data
    local_file_path : Optional[str]
    video_metadata :Dict[str , Any] # {'resolution':'1080p'}
    transcript : Optional[str]
    ocr_text : List[str]

    # analysis output
    # stores the list of all theh violation found by AI
    compliance_results :Annotated[List[ComplianceIssue] , operator.add]

    # final deliverables
    final_status :str # PASS | FAIL
    final_report :str # %md format

    # system observability
    # errors : API timeout , System level error
    errors:Annotated[List[str] , operator.add]
