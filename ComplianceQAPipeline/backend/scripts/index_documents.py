import os
import glob
import logging
from dotenv import load_dotenv
load_dotenv(override=True)

# document loaders and splitters
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# azure components 
from langchain_openai import AzureOpenAIEmbeddings
from langchain_community.vectorstores import AzureSearch

# setup logging
logging.basicConfig(
    level=logging.INFO,
    format= "%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger('indexer')

def index_docs():
    '''
        Reads the PDFs , chunks them , and upload them to azure ai search
    ''' 

    # define paths ,we look for data folder

    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_folder = os.path.join(current_dir , ".../.../backend/data")

    # check for env var
    logger.info("="*60)
    logger.info("Env Config Check: ")
    logger.info(f'Azure_OPENAI_ENDPOINT : {os.getenv('AZURE_OPENAI_ENDPOINT')}')
    logger.info(f'Azure_OPENAI_API_VERSION : {os.getenv('AZURE_OPENAI_API_VERSION')}')
    logger.info(f'Embedding Deployement : {os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT' , 'text-embedding-3-small')}')
    logger.info(f'Azure_SEARCH_ENDPOINT : {os.getenv('AZURE_SEARCH_ENDPOINT')}')
    logger.info(f'Azure_SEARCH_INDEX_NAME : {os.getenv('AZURE_SEARCH_INDEX_NAME')}')
    logger.info("="*60)

    # validate the reqd env var

    required_vars = [
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_API_KEY",
        "AZURE_SEARCH_ENDPOINT",
        "AZURE_SEARCH_INDEX_NAME"
    ]

    missing_var = [var for var in required_vars if not os.getenv(var) ]
    if missing_var:
        logger.error(f'Missing {missing_var}')
        logger.error('Pls chck your .env file')
        return
    
    # initilaze the embeddig model

    try:
        logger.info("Initializing Azure Open AI Embeddings")
        embeddings = AzureOpenAIEmbeddings(
            azure_deployment=os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT' , 'text-embedding-3-small'),
            azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT'),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            openai_api_version = os.getenv('AZURE_OPENAI_API_VERSION' , "2024-02-01")
        )

        logger.info("Embedding Model Initialized Successfully")

    except Exception as e:
        logger.error(f"Failed {e}")
        logger.error(f'verify your azure openai deployement name and endpoints')
        return 
    
    #initialize azure search

    try:
        logger.info("Initializing Azure AI Search Vector Store")
        embeddings = AzureSearch(
            azure_search_endpoint=os.getenv('AZURE_SEARCH_ENDPOINT'),
            azure_search_key=os.getenv('AZURE_SEARCH_API_KEY'),
            index_name=os.getenv("AZURE_SEARCH_INDEX_NAME"),
            embedding_function=embeddings.embed_query
        )

        logger.info(f"Vector Store initialized")

    except Exception as e:
        logger.error(f"Failed {e}")
        logger.error(f'verify your azure search endpoint , api key and index name')
        return
    
    # Find pdf files

    pdf_files = glob.glob(os.path(data_folder , "*.pdf"))
    if not pdf_files:
        logger.warning(f'No pdf files in data folder. please add {data_folder}')
    logger.info(f'Found {len(pdf_files)} : {[os.path.basename(f) for f in pdf_files]}')


    all_splits = []

    for pdf_path in pdf_files:
        try:
            logger.info(f'Loading : {os.path.basename(pdf_path)}')
            loader = PyPDFLoader(pdf_path)
            raw_docs = loader.load()


            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size = 1000,
                chunk_overlap = 200
            )

            splits = text_splitter.split_documents(raw_docs)
            for split in splits:
                splits.metadata['source'] = os.path.basename(pdf_path)
            
            all_splits.extend(splits)
            logger.info(f'Split into {len(splits)} chunks')

        except Exception as e:
            logger.info(f'Failed to process {pdf_path} : {e}')

        # upload to Azure

        if all_splits:
            logger.info(f"Uploading {len(all_splits)} chhunks to azure ai search index '{index_name}'")
            try:
                vector_store.add_documents(documents = all_splits)
                logger.info("="*60)
                logger.info("Indexing Complete knowledge Base is ready")
                logger.info(f'Total chunks indexed : {len(all_splits)}')
                logger.info("="*60)
            except Exception as e:
                logger.error(f'Failed to upload the docs to azure search {e}')
                logger.error(f'Check Configs')
            
        else:
            logger.warning(f'No docs found')

    if __name__ == "__main__":
        index_docs()

