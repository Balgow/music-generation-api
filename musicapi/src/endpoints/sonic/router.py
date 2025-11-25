import json
import logging
from typing import Optional
from fastapi.responses import ORJSONResponse

from fastapi import APIRouter, Depends, Form, HTTPException

from utils.response import get_response
from repository.models import Client, Tasks
from endpoints.auth.security import validate_client_by_token
from utils.exceptions import MetadataParsingException
from .schemas import SonicCreateRequest, SonicExtendRequest, SonicConcatRequest

logger = logging.getLogger("musicapi")
router = APIRouter()

@router.post("/create/", response_class=ORJSONResponse)
async def create_sonic(
    metadata: Optional[str] = Form(None), 
    payload: SonicCreateRequest = Depends(SonicCreateRequest.as_form),
    client: Client = Depends(validate_client_by_token),
):
    try:
        if metadata:
            metadata = json.loads(metadata)
        else:
            metadata = {}
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail = "Invalid JSON format")
    
    try:
        params = {k:v for k, v in payload if v}
    
        task = await Tasks.create(
            type='sonic_create',
            parameters_json = params,
            client=client,
            metadata = metadata
        )
        logging.info(f'*** Sonic_create Task({task.task_id}) ***')
        return get_response(data={"task_id": str(task.task_id)}, message="Task created successfully")
    

    except MetadataParsingException as e:
        logger.error(f"Metadata parsing error: {e}")
        raise HTTPException(status_code=400, detail="Invalid metadata format")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
    

@router.post("/extend/", response_class=ORJSONResponse)
async def extend_sonic(
    metadata: Optional[str] = Form(None), 
    payload: SonicExtendRequest = Depends(SonicExtendRequest.as_form),
    client: Client = Depends(validate_client_by_token),
):
    try:
        if metadata:
            metadata = json.loads(metadata)
        else:
            metadata = {}
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail = "Invalid JSON format")
    
    try:
        params = {k:v for k, v in payload if v}
    
        task = await Tasks.create(
            type='sonic_extend',
            parameters_json = params,
            client=client,
            metadata = metadata
        )
        logging.info(f'*** sonic_extend Task({task.task_id}) ***')
        return get_response(data={"task_id": str(task.task_id)}, message="Task created successfully")
    

    except MetadataParsingException as e:
        logger.error(f"Metadata parsing error: {e}")
        raise HTTPException(status_code=400, detail="Invalid metadata format")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
    

@router.post("/concat/", response_class=ORJSONResponse)
async def concat_sonic(
    metadata: Optional[str] = Form(None), 
    payload: SonicConcatRequest = Depends(SonicConcatRequest.as_form),
    client: Client = Depends(validate_client_by_token),
):
    try:
        if metadata:
            metadata = json.loads(metadata)
        else:
            metadata = {}
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail = "Invalid JSON format")
    
    try:
        params = {k:v for k, v in payload if v}
    
        task = await Tasks.create(
            type='sonic_concat',
            parameters_json = params,
            client=client,
            metadata = metadata
        )
        logging.info(f'*** sonic_concat Task({task.task_id}) ***')
        return get_response(data={"task_id": str(task.task_id)}, message="Task created successfully")
    

    except MetadataParsingException as e:
        logger.error(f"Metadata parsing error: {e}")
        raise HTTPException(status_code=400, detail="Invalid metadata format")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")