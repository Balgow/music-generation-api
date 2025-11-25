import logging
import asyncio
from repository.models import Tasks
from services.sonic_requests import send_create_sonic, get_task_sonic

logger = logging.getLogger("musicapi")

async def process_sonic_tasks():
    pending_tasks = await Tasks.filter(status='pending').order_by('id')
    
    if not pending_tasks:
        return
    
    logger.info(f'***   Received {len(pending_tasks)} Pending Tasks   ***')
    
    for task in pending_tasks:
        try:
            if task.type == 'sonic_create':
                task.status = 'starting'
                task.update_datetime()
                await task.save()
                asyncio.create_task(sonic_create(task))
            if task.type == 'sonic_extend':
                task.status = 'starting'
                task.update_datetime()
                await task.save()
                asyncio.create_task(sonic_extend(task))
            if task.type == 'sonic_concat':
                task.status = 'starting'
                task.update_datetime()
                await task.save()
                asyncio.create_task(sonic_concat(task))
                
        except Exception as e:
            task.status = 'failed'
            await task.save()
            logger.info(f'***   Task {task.task_id} Failed: {str(e)}   ***')
            

async def sonic_create(task: Tasks):
    try:
        custom_mode = task.parameters_json.get("custom_mode", False)
        lyrics = task.parameters_json.get("lyrics", "")
        description_prompt = task.parameters_json.get("description_prompt", "")
        title = task.parameters_json.get("title", "")
        tags = task.parameters_json.get("tags", "")
        negative_tags = task.parameters_json.get("negative_tags", "")
        make_instrumental = task.parameters_json.get("make_instrumental", False)
        model = task.parameters_json.get("model", "sonic-v4")
        
        payload = {
            "custom_mode": custom_mode,
            "prompt": lyrics,
            "gpt_description_prompt": description_prompt,
            "title": title,
            "tags": tags,
            "negative_tags": negative_tags,
            "make_instrumental": make_instrumental,
            "mv": model
        }
        
        result = await send_create_sonic(payload)
        if "error" in result:
            task.status = 'failed'
            task.result.append(result)
            task.update_datetime()
            await task.save()
            logger.info(f'***   Task {task.task_id} Failed: {result["error"]}   ***')
            return
        
        task.api_task_id = result.get("task_id")
        task.status = 'processing'
        task.update_datetime()
        await task.save()
        logger.info(f'***   Task {task.task_id} Created Sonic Task: {task.api_task_id}   ***')
        return
    
    except Exception as e:
        task.status = 'failed'
        task.result.append({"error": str(e)})
        task.update_datetime()
        await task.save()
        logger.info(f'***   Task {task.task_id} Failed: {str(e)}   ***')
        return

async def sonic_extend(task: Tasks):
    try:
        custom_mode = task.parameters_json.get("custom_mode", False)
        prompt = task.parameters_json.get("prompt", "")
        continue_clip_id = task.parameters_json.get("continue_clip_id", "")
        continue_at = task.parameters_json.get("continue_at", 0)
        tags = task.parameters_json.get("tags", "")
        negative_tags = task.parameters_json.get("negative_tags", "")
        title = task.parameters_json.get("make_instrumental", "")
        model = task.parameters_json.get("model", "sonic-v4")
        
        payload = {
            "task_type": "extend_music",
            "custom_mode": custom_mode,
            "prompt": prompt,
            "continue_clip_id": continue_clip_id,
            "title": title,
            "tags": tags,
            "negative_tags": negative_tags,
            "continue_at": continue_at,
            "mv": model
        }
        
        result = await send_create_sonic(payload)
        if "error" in result:
            task.status = 'failed'
            task.result.append(result)
            task.update_datetime()
            await task.save()
            logger.info(f'***   Task {task.task_id} Failed: {result["error"]}   ***')
            return
        
        task.api_task_id = result.get("task_id")
        task.status = 'processing'
        task.update_datetime()
        await task.save()
        logger.info(f'***   Task {task.task_id} Created Sonic Extend Task: {task.api_task_id}   ***')
        return
    
    except Exception as e:
        task.status = 'failed'
        task.result.append({"error": str(e)})
        task.update_datetime()
        await task.save()
        logger.info(f'***   Task {task.task_id} Failed: {str(e)}   ***')
        return
    
async def sonic_concat(task: Tasks):
    try:
        continue_clip_id = task.parameters_json.get("continue_clip_id", "")
        
        payload = {
            "task_type": "concat_music",
            "continue_clip_id": continue_clip_id,
        }
        
        result = await send_create_sonic(payload)
        if "error" in result:
            task.status = 'failed'
            task.result.append(result)
            task.update_datetime()
            await task.save()
            logger.info(f'***   Task {task.task_id} Failed: {result["error"]}   ***')
            return
        
        task.api_task_id = result.get("task_id")
        task.status = 'processing'
        task.update_datetime()
        await task.save()
        logger.info(f'***   Task {task.task_id} Created Sonic concat Task: {task.api_task_id}   ***')
        return
    
    except Exception as e:
        task.status = 'failed'
        task.result.append({"error": str(e)})
        task.update_datetime()
        await task.save()
        logger.info(f'***   Task {task.task_id} Failed: {str(e)}   ***')
        return
    

async def check_sonic_status():
    processing_tasks = await Tasks.filter(status='processing').order_by('id')
    
    if not processing_tasks:
        return
    
    logger.info(f'***   Received {len(processing_tasks)} Processing Tasks   ***')
    
    for task in processing_tasks:
        try:
            result = await get_task_sonic(task.api_task_id)
            if "type" in result:
                if result.get("type") == "not_ready":
                    continue
                if result.get("type") == 'api_error':
                    task.status = 'failed'
                    task.result.append(result)
                    task.update_datetime()
                    await task.save()
                    logger.info(f'***   Task {task.task_id} Failed: {result}   ***')
                    return
            if "error" in result:
                task.status = 'failed'
                task.result.append(result)
                task.update_datetime()
                await task.save()
                logger.info(f'***   Task {task.task_id} Failed: {result}   ***')
                return
            if result.get('code') == 200:
                task.status = 'success'
                task.result = result.get('data')
                task.update_datetime()
                await task.save()
                logger.info(f'***   Task {task.task_id} Status Updated: {task.status}   ***')
                return
            
        except Exception as e:
            task.status = 'failed'
            task.result.append({"error": str(e)})
            task.update_datetime()
            await task.save()
            logger.info(f'***   Task {task.task_id} Failed: {str(e)}   ***')
            return