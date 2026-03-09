import json
import os
import shutil
import tempfile

import chainlit as cl
from langchain_core.messages import AIMessage, HumanMessage

from app.agent.graph import compiled_graph
from app.rag.ingestion import ingest_documents

TOOL_LABELS = {
    "search_knowledge_base": "Searching knowledge base",
    "search_web": "Searching the web",
}


@cl.on_chat_start
async def on_chat_start():
    """On session start, offer file upload and initialize message history."""
    cl.user_session.set("message_history", [])

    files = await cl.AskFileMessage(
        content=(
            "Welcome! You can upload documents (PDF, DOCX, TXT) to chat with them, "
            "or just start asking questions.\n\n"
            "Upload a file now, or click **Skip** to continue."
        ),
        accept=[
            "application/pdf",
            "text/plain",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ],
        max_size_mb=50,
        timeout=30,
        raise_on_timeout=False,
    ).send()

    if files:
        await _handle_uploaded_files(files)
    else:
        await cl.Message(content="No files uploaded. Ask me anything!").send()


async def _handle_uploaded_files(files: list):
    """Ingest uploaded files into pgvector."""
    msg = await cl.Message(content="Processing your document(s)...").send()

    with tempfile.TemporaryDirectory() as tmpdir:
        for f in files:
            dest = os.path.join(tmpdir, os.path.basename(f.path))
            shutil.copy(f.path, dest)

        try:
            ingest_documents(tmpdir)
            msg.content = (
                f"Ingested {len(files)} file(s) into the knowledge base. "
                "You can now ask questions about them!"
            )
        except Exception as e:
            msg.content = f"Failed to process documents: {e}"

    await msg.update()


@cl.on_message
async def on_message(message: cl.Message):
    """Receives user messages and streams the agent response."""
    history = cl.user_session.get("message_history", [])
    history.append(HumanMessage(content=message.content))

    response_msg = cl.Message(content="")
    await response_msg.send()

    final_content = ""
    # track open cl.Step objects by tool call id
    active_steps: dict[str, cl.Step] = {}

    async for event in compiled_graph.astream_events(
        {"messages": history},
        version="v2",
    ):
        kind = event["event"]
        name = event.get("name", "")

        # --- Tool call started (LLM emitted a tool_call) ---
        if kind == "on_chat_model_stream":
            chunk = event.get("data", {}).get("chunk")
            if chunk is None:
                continue
            # Stream text tokens (skip tool-call chunks which have no text content)
            if hasattr(chunk, "content") and isinstance(chunk.content, str) and chunk.content:
                await response_msg.stream_token(chunk.content)
                final_content += chunk.content

        # --- Tool execution started ---
        elif kind == "on_tool_start":
            tool_name = name
            tool_input = event.get("data", {}).get("input", {})
            run_id = event.get("run_id", tool_name)

            label = TOOL_LABELS.get(tool_name, f"Running tool: {tool_name}")
            query = tool_input.get("query", "") if isinstance(tool_input, dict) else str(tool_input)

            step = cl.Step(name=label, type="tool", show_input=True)
            step.input = query
            await step.send()
            active_steps[run_id] = step

        # --- Tool execution finished ---
        elif kind == "on_tool_end":
            run_id = event.get("run_id", "")
            output = event.get("data", {}).get("output", "")

            step = active_steps.pop(run_id, None)
            if step:
                # Truncate very long outputs to keep the UI readable
                output_str = str(output)
                step.output = output_str[:2000] + ("..." if len(output_str) > 2000 else "")
                await step.update()

    if not final_content:
        result = await compiled_graph.ainvoke({"messages": history})
        last_msg = result["messages"][-1]
        final_content = last_msg.content if hasattr(last_msg, "content") else str(last_msg)
        response_msg.content = final_content
        await response_msg.update()

    history.append(AIMessage(content=final_content))
    cl.user_session.set("message_history", history)
