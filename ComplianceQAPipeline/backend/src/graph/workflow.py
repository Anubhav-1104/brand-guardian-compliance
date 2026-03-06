'''
    This module defines the DAG : Directed Acyclic Graph that orchestrates the vdo compliance
    audit process.
    connects the nodes using the StateGraph from LangGraph
    START -> index_video_node -> audit_content_node -> END
'''

from langgraph.graph import StateGraph , END
from .state import VideoAuditState 
from .nodes import index_video_node, audio_content_node


def create_graph():
    '''
        Construct and compiles the LangGraph Workflow
        Returns:
        Compiled Graph : runnable graph obj for execution
    '''

    # initialize the hraph with state schema

    workflow = StateGraph(VideoAuditState)
    # add nodes
    workflow.add_node('indexer', index_video_node)
    workflow.add_node('auditor' , audio_content_node)
    #define the entry point
    workflow.set_entry_point('indexer')
    # defines the edges
    workflow.add_edge('indexer' , 'auditor')
    workflow.add_edge('auditor' , END)

    # compile
    app = workflow.compile()
    return app

app = create_graph()