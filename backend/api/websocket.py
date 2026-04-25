import json
import asyncio
import base64
import numpy as np
import torch
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from brain.llm import LLMHandler
from brain.router import IntentRouter
from brain.memory import MemoryHandler
from brain.actions import ActionHandler
from tts.edge_tts_service import tts_service
from brain.guardrails import process_filter

router = APIRouter()
from brain.service import llm, memory, actions, intent_router, pm, task_classifier
from brain.memory_learning import learn_from_conversation
import time
import traceback
import os

async def safe_send_json(websocket: WebSocket, data: dict):
    """Sends JSON only if the connection is still open."""
    try:
        if websocket.client_state.name == "CONNECTED" and websocket.application_state.name == "CONNECTED":
            await websocket.send_json(data)
    except Exception as e:
        # Don't log if it's just a closure
        if "WebSocket is not connected" not in str(e):
            print(f"  [WS] Safe send failed: {e}")

async def send_tts_for_sentence(websocket: WebSocket, text_to_speak: str, pilot_name: str):
    """Process TTS for a single sentence and send audio chunks over WebSocket."""
    try:
        async for audio_tensor, words_metadata in tts_service.stream_speech(text_to_speak, pilot_name):
            if audio_tensor is not None:
                import io
                import soundfile as sf
                
                # Convert torch tensor to numpy array
                audio_np = audio_tensor.numpy()
                
                # Write to an in-memory WAV file
                wav_io = io.BytesIO()
                sf.write(wav_io, audio_np, 24000, format='WAV', subtype='PCM_16')
                audio_bytes = wav_io.getvalue()
                
                audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
                
                await safe_send_json(websocket, {
                    "type": "audio",
                    "data": audio_base64,
                    "format": "wav",
                    "words": words_metadata
                })
    except Exception as e:
        print(f"  [WS] TTS streaming error: {e}")

async def send_pre_recorded_audio(websocket: WebSocket, file_path: str):
    """Read a pre-recorded WAV file and send it over WebSocket."""
    try:
        # Resolve to absolute path relative to backend root
        backend_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        abs_path = os.path.join(backend_root, file_path)

        if not os.path.exists(abs_path):
            print(f"  [WS] Pre-recorded audio not found: {abs_path}")
            return

        with open(abs_path, "rb") as f:
            audio_bytes = f.read()
            audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
            
            await safe_send_json(websocket, {
                "type": "audio",
                "data": audio_base64,
                "format": "wav",
                "words": [] # No word metadata for static clips
            })
            print(f"  [WS] Pre-recorded audio sent: {abs_path}")
    except Exception as e:
        print(f"  [WS] Error sending pre-recorded audio: {e}")

def clean_text_for_tts(text: str) -> str:
    """
    Speech-optimized text cleaner for Edge TTS.
    Preserves word integrity while removing problematic symbols.
    """
    import re
    # Remove markdown formatting
    cleaned = re.sub(r'[*_#`~]', '', text)
    # STRIP EMOJIS: Remove all characters in the emoji/extended symbol range
    # This prevents Edge TTS from reading "smiling face with heart eyes" etc.
    cleaned = re.sub(r'[^\x00-\x7F\u00A0-\u017F\u0400-\u04FF\u0600-\u06FF\u0900-\u097F]+', ' ', cleaned)
    # REPLACE problematic symbols with spaces, but KEEP apostrophes and natural pause markers (. , ! ? ')
    cleaned = re.sub(r'[;:\-\(\)\[\]\{\}\/\\|<>@#$%^&*=+~—–]', ' ', cleaned)
    # Ensure punctuation has a space after it if it doesn't already, except for apostrophes
    cleaned = re.sub(r'([.,!?])(?=[^\s])', r'\1 ', cleaned)
    # Collapse multiple spaces
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned

@router.websocket("/stream")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("  [WS] Client connected")
    
    try:
        while True:
            # Lifecycle variables initialized to prevent UnboundLocalError
            full_response = ""
            output_type = "response"
            corrected_message = ""
            grand_route = {}
            
            # Receive text data (prompt) from frontend
            data = await websocket.receive_text()
            payload = json.loads(data)
            user_message = payload.get("message", "")
            pilot_name = payload.get("pilot", "Pepper")
            session_id = payload.get("session_id", "default")
            
            start_time = time.time()
            print(f"  [WS] Received prompt: {user_message}")
            print(f"  [WS] Active Pilot: {pilot_name}")

            # 1. Store user message in memory (Wait until AFTER Grand Route to store corrected text!)
            if user_message == "NO_SPEECH_DETECTED_FALLBACK_PHRASE":
                # INSTANT FALLBACK: Don't call LLM, just provide a standard response
                fallback_text = "I'm sorry, I didn't quite catch that. Could you please repeat?"
                await safe_send_json(websocket, {"type": "text_delta", "content": fallback_text})
                await send_tts_for_sentence(websocket, fallback_text, pilot_name)
                await safe_send_json(websocket, {"type": "end"})
                continue

            try:
                # ── GRAND ROUTING ──
                start_route_time = time.time()
                print(f"  [WS] Routing input: \"{user_message[:50]}...\"")
                
                if pilot_name in ["Zoya", "Aarav"]:
                    grand_route = {
                        "Corrected_Text": user_message,
                        "Intent": "Response",
                        "Category": None,
                        "Execution_Target": None,
                        "Task": None,
                        "Permission": "not_required",
                        "Confidence_Score": 1.0,
                        "Action_Description": "None",
                        "Clarification_Question": "None"
                    }
                else:
                    try:
                        # Safety timeout for Grand Router to prevent silent hangs
                        print("  [WS] Calling Grand Router...")
                        router_start = time.time()
                        grand_route = await asyncio.wait_for(llm.parse_grand_route(user_message), timeout=5.0) # Reduced timeout for faster failure
                        print(f"  [WS] Grand Router Response received in {time.time() - router_start:.2f}s")
                    except asyncio.TimeoutError:
                        print("  [WS] Grand Router TIMEOUT - using raw message as fallback")
                        grand_route = {"Corrected_Text": user_message, "Intent": "Response"}
                    
                print(f"  [WS] Grand Route total cycle: {time.time() - start_route_time:.2f}s (Intent: {grand_route.get('Intent')})")
                
                corrected_message = grand_route.get("Corrected_Text", user_message)
                intent_result = grand_route.get("Intent", "Response").lower()
                
                # Send the corrected text back to the frontend to update the user's chat bubble
                print(f"  [WS] Sending corrected text: \"{corrected_message[:30]}...\"")
                await safe_send_json(websocket, {
                    "type": "corrected_text", 
                    "content": corrected_message,
                    "intent": intent_result
                })

                memory.add_message("user", corrected_message, session_id)

                # ── HIGH ACCURACY DIFFERENTIATION ──
                # Use LLaMA 70B Differentiation Engine to decide if it's a Task (to be saved/executed) or a Response
                print(f"  [WS] Running Differentiation Engine on: \"{corrected_message[:50]}...\"")
                diff_results = await task_classifier.classify_statements_async([corrected_message])
                
                if diff_results:
                    task_info = diff_results[0]
                    output_type = task_info.get("type", "Response").lower() # "task" or "response"
                    confidence = task_info.get("confidence", 0.0)
                    is_mixed = task_info.get("is_mixed_intent", False)
                    print(f"  [WS] Differentiated as: {output_type.upper()} (Confidence: {confidence:.2f}, Mixed: {is_mixed})")
                else:
                    output_type = "response"
                    is_mixed = False
                    task_info = {}

                # FORCE TASK if Grand Router detected ACTION
                if intent_result == "action":
                    output_type = "task"
                    print(f"  [WS] FORCING Task flow because Grand Router detected ACTION.")

                history = memory.get_history(session_id)
                history_for_llm = history[:-1] if history else []
                
                # ── TASK / RESPONSE BRANCHING ──
                if output_type == "response":
                    # Proceed with normal conversational stream
                    stream_source = llm.generate_stream(corrected_message, history=history_for_llm, pilot_name=pilot_name)

                    # ── PARALLEL STREAMING ENGINES ──
                    tts_queue = asyncio.Queue()
                    
                    async def tts_worker():
                        """Consumes sentences from the queue and streams audio chunks."""
                        while True:
                            try:
                                # Wait for chunk with timeout to prevent hangs on long responses
                                chunk = await asyncio.wait_for(tts_queue.get(), timeout=30.0)
                                if chunk is None:
                                    tts_queue.task_done()  # Mark sentinel as done BEFORE break
                                    break
                                
                                clean_chunk = clean_text_for_tts(chunk)
                                if clean_chunk:
                                    await send_tts_for_sentence(websocket, clean_chunk, pilot_name)
                                tts_queue.task_done()  # Mark real chunk as done
                            except asyncio.TimeoutError:
                                break
                            except Exception as worker_err:
                                print(f"  [WS] Worker error: {worker_err}")
                                try: tts_queue.task_done()
                                except: pass

                    tts_task = asyncio.create_task(tts_worker())

                    sentence_buffer = ""
                    full_response = ""
                    first_text_sent = False
                    first_audio_sent = False
                    
                    print(f"  [WS] Starting LLM stream for prompt: \"{user_message}\"")
                    async for token in stream_source:
                        if not first_text_sent:
                            print(f"  [WS] First text token after {time.time() - start_time:.2f}s")
                            first_text_sent = True

                        full_response += token
                        sentence_buffer += token
                        await safe_send_json(websocket, {"type": "text_delta", "content": token})

                        words_in_buffer = sentence_buffer.split()
                        has_trailing_space = token.endswith(" ") or token.endswith("\n") or token.endswith("\r")
                        
                        should_flush = (len(words_in_buffer) >= 7 and has_trailing_space) or \
                                      (not first_audio_sent and len(words_in_buffer) >= 1 and has_trailing_space)
                        
                        if should_flush:
                            chunk = sentence_buffer.strip()
                            if chunk:
                                if not first_audio_sent:
                                    first_audio_sent = True
                                await tts_queue.put(chunk)
                            sentence_buffer = ""

                        if len(full_response.split()) % 15 == 0:
                            await safe_send_json(websocket, {"type": "heartbeat"})

                    # Flush any remaining text and signal worker to stop
                    final_chunk = sentence_buffer.strip()
                    if final_chunk and len(final_chunk) > 1:
                        await tts_queue.put(final_chunk)
                    
                    await tts_queue.put(None)  # Sentinel
                    try:
                        await asyncio.wait_for(tts_task, timeout=300.0) 
                    except asyncio.TimeoutError:
                        tts_task.cancel()

                    if full_response.strip():
                        print(f"  [WS] Saving response to memory ({len(full_response)} chars)")
                        memory.add_message("assistant", full_response, session_id)
                        asyncio.create_task(learn_from_conversation(session_id, memory))
                        asyncio.create_task(tts_service.save_to_voices_folder(full_response.strip(), pilot_name, session_id))
                
                else:
                    # IT IS A TASK: We generate a short FORMAL confirmation
                    print(f"  [WS] Task detected. Generating formal confirmation...")
                    confirmation_text = await llm.generate_task_confirmation(corrected_message, pilot_name)
                    full_response = confirmation_text

                    # Stream text delta
                    await safe_send_json(websocket, {"type": "text_delta", "content": confirmation_text})
                    
                    # Stream audio for confirmation
                    async def tts_task_confirmation():
                        clean_msg = clean_text_for_tts(confirmation_text)
                        if clean_msg:
                            await send_tts_for_sentence(websocket, clean_msg, pilot_name)
                    
                    await tts_task_confirmation()
                    memory.add_message("assistant", confirmation_text, session_id)

                # ── TASK / ACTION EXECUTION ──
                # If the differentiation engine flagged this as a TASK, handle it professionally
                # ── TASK / ACTION EXECUTION ──
                if output_type == "task":
                    print("  [WS] Processing identified TASK...")
                    
                    # Map to Action Data for execution
                    action_data = {
                        "action_type": grand_route.get("Task", "unknown"),
                        "action_description": grand_route.get("Action_Description", corrected_message),
                        "arguments": grand_route.get("Arguments") or grand_route.get("arguments", {}),
                        "requires_approval": grand_route.get("Permission", "required") == "required",
                        "differentiation_type": "Task",
                        "possible_actions": task_info.get('possible_actions', []),
                        "Execution_Target": grand_route.get("Execution_Target"),
                        "Category": grand_route.get("Category"),
                    }
                    
                    # Execute through brain/actions logic
                    action_result = await actions.handle(action_data, session_id=session_id)
                    
                    # SENSITIVE ACTION: Pause for user approval ONLY if required
                    if action_result.get("status") == "pending_approval":
                        await safe_send_json(websocket, {
                            "type": "approval_required",
                            "action_type": action_result["action_type"],
                            "description": action_result["message"],
                            "is_risky": action_result.get("is_risky", False),
                            "differentiation_type": "Task",
                            "possible_actions": action_data.get("possible_actions")
                        })
                        
                        print(f"  [WS] Awaiting Task approval for: \"{action_data.get('action_description')}\"")
                        try:
                            # Inner function to handle incoming approval
                            async def wait_for_approval():
                                while True:
                                    try:
                                        data = await websocket.receive_text()
                                        payload = json.loads(data)
                                        if payload.get("type") == "action_approval":
                                            return payload
                                    except WebSocketDisconnect:
                                        print("  [WS] Disconnect during approval wait.")
                                        return None
                                    except Exception as e:
                                        print(f"  [WS] Error in approval wait: {e}")
                                        return None
                            
                            approval_payload = await asyncio.wait_for(wait_for_approval(), timeout=120.0)
                            
                            if not approval_payload:
                                # Connection lost or error occurred
                                break

                            if approval_payload.get("approved"):
                                print("  [WS] User APPROVED Task.")
                                auth_clip = f"static/references/{pilot_name.lower()}_authorized.wav"
                                await send_pre_recorded_audio(websocket, auth_clip)
                                action_result = await actions.handle({**action_data, "requires_approval": False}, session_id=session_id)
                                action_result["status"] = "completed"
                            else:
                                print("  [WS] User CANCELLED Task.")
                                deny_clip = f"static/references/{pilot_name.lower()}_denied.wav"
                                await send_pre_recorded_audio(websocket, deny_clip)
                                action_result["status"] = "cancelled"
                        except asyncio.TimeoutError:
                            print("  [WS] Task approval timed out.")
                            action_result["status"] = "timeout"
                    
                    # Process results: Archive ONLY if not completed
                    final_action_status = action_result.get("status")
                    actual_message = action_result.get("message", full_response)
                    
                    # If completed, we update the response and skip file save
                    if final_action_status == "completed":
                        # Speak the actual result if it's different from the formal confirmation
                        if actual_message != full_response:
                            await safe_send_json(websocket, {"type": "text_delta", "content": f"\n\n{actual_message}"})
                            await send_tts_for_sentence(websocket, clean_text_for_tts(actual_message), pilot_name)
                            memory.add_message("assistant", actual_message, session_id)
                        
                        filter_result = process_filter(
                            intent="action", 
                            user_message=corrected_message, 
                            ai_response=actual_message, 
                            action_data=action_data,
                            session_id=session_id,
                            action_status="completed"
                        )
                    else:
                        # For pending/failed/cancelled, keep the archive
                        filter_result = process_filter(
                            intent="action", 
                            user_message=corrected_message, 
                            ai_response=full_response, 
                            action_data=action_data,
                            session_id=session_id
                        )
                    
                    # Notification cleanup
                    if final_action_status == "completed":
                        msg = f"Task completed: {actual_message}"
                    elif final_action_status == "failed":
                        msg = f"Task execution failed: {action_result.get('message')}"
                    else:
                        msg = f"Task saved: {filter_result.get('task_file')}"
                    
                    await safe_send_json(websocket, {
                        "type": "task_completion",
                        "status": "success" if final_action_status == "completed" else ("failed" if final_action_status == "failed" else "archived"),
                        "message": msg,
                        "task_file": filter_result.get("task_file"),
                        "intent": "action"
                    })
                    print(f"  [WS] Action result processed: {final_action_status}")


                # Final cleanup NO MATTER WHAT
            except Exception as e:
                print(f"  [WS] Inner Error: {e}")
                traceback.print_exc()
                await safe_send_json(websocket, {"type": "error", "message": str(e)})
            finally:
                # Signal end of stream NO MATTER WHAT
                await safe_send_json(websocket, {"type": "end"})
                duration = time.time() - start_time
                print(f"  [WS] Turn completed in {duration:.2f}s")


    except WebSocketDisconnect:
        print("  [WS] Client disconnected")
        # Ensure partial response is saved even on sudden disconnect
        if 'full_response' in locals() and full_response.strip():
            print(f"  [WS] Saving partial response to memory after disconnect")
            memory.add_message("assistant", full_response, session_id)
    except Exception as e:
        print(f"  [WS] Error: {e}")
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except:
            pass
