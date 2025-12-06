"""
Gradio Interface for POC

This module creates the Gradio UI for the POC application.
It provides a simple interface for querying the system and viewing results.

Why:
- Provides user interface for POC
- Handles user interactions
- Displays query results
- Shows MD file output

What:
- Creates Gradio interface
- Handles query submission
- Calls agent processing
- Displays results and MD file
"""

from pathlib import Path
from typing import Any, Dict

import gradio as gr

from ..exceptions.custom_exceptions import AgentError
from ..utils.logger_setup import get_logger
from ..agents.facade import process_query
from ..agents.md_writer import create_md_file, get_md_path

logger = get_logger(__name__)


def create_gradio_app(
    vector_store: Any, config: Dict[str, Any]
) -> gr.Blocks:
    """
    Create Gradio application interface.

    This function creates and configures the Gradio UI for the POC application.
    It sets up the interface for querying and displays results.

    Why:
    - Main entry point for UI creation
    - Configures Gradio interface
    - Handles user interactions
    - Displays results

    What:
    - Creates Gradio Blocks interface
    - Sets up input/output components
    - Configures query handling
    - Returns configured app

    Args:
        vector_store: Vector store instance for retrieval.
        config: Configuration dictionary.

    Returns:
        gr.Blocks: Configured Gradio application.

    Example:
        >>> app = create_gradio_app(vector_store, config)
        >>> app.launch()
    """
    output_dir = Path(config.get("OUTPUT_DIR", "data/outputs"))
    output_dir.mkdir(parents=True, exist_ok=True)

    def handle_query(query: str) -> tuple[str, str | None]:
        """
        Handle user query submission.

        This function processes the user's query through the agent system
        and returns a status message and path to the generated MD file.

        Why:
        - Handles query processing
        - Creates MD file
        - Processes through agents
        - Returns results

        What:
        - Creates new MD file
        - Processes query
        - Returns status and file path
        - Handles errors

        Args:
            query: User query string.

        Returns:
            tuple[str, str | None]: Status message and MD file path (or None on error).
        """
        if not query or not query.strip():
            return "Please enter a query", None

        try:
            # Create MD file
            md_file = create_md_file(output_dir)
            md_path = get_md_path(md_file)

            # Process query
            status = process_query(
                query=query,
                vector_store=vector_store,
                md_file=md_file,
                config=config,
            )

            # Return response
            response = f"""✅ Response generated successfully!

📄 MD File: `{md_path}`

{status}
"""
            return response, str(md_path)

        except AgentError as e:
            logger.error(f"Agent error: {e}")
            return f"❌ Error: {e}", None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return f"❌ Unexpected error: {e}", None

    # Create Gradio interface
    with gr.Blocks(title="Local RAG POC") as app:
        gr.Markdown("# 🚀 Local RAG POC")

        with gr.Row():
            query_input = gr.Textbox(
                label="Query",
                placeholder="Ask a question about the documents...",
                lines=3,
            )

        with gr.Row():
            submit_btn = gr.Button("Submit", variant="primary")

        with gr.Row():
            response_output = gr.Markdown(label="Response")
            md_file_output = gr.File(label="MD File")

        submit_btn.click(
            fn=handle_query,
            inputs=query_input,
            outputs=[response_output, md_file_output],
        )

    return app

