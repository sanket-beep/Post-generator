from langgraph.graph import StateGraph, END
from drive_operations import download_google_doc
from nodes_logic import GraphState, cleaner_node, understanding_node, post_generator_node, image_prompt_node, validator_node, route_validation, generate_image_node, save_image_node, drive_upload_node, markdown_writer_node


builder = StateGraph(GraphState)
# Add nodes
builder.add_node("cleaner", cleaner_node)
builder.add_node("understanding", understanding_node)
#builder.add_node("structuring", structuring_node)
builder.add_node("post_generator", post_generator_node)
#builder.add_node("humanizer", humanizer_node)
builder.add_node("image_prompt", image_prompt_node)
builder.add_node("validator", validator_node)
builder.add_node("generate_image", generate_image_node)
builder.add_node("save_image", save_image_node)
builder.add_node("markdown_writer", markdown_writer_node)
builder.add_node("drive_upload", drive_upload_node)

# Define flow
builder.set_entry_point("cleaner")

builder.add_edge("cleaner", "understanding")
#builder.add_edge("understanding", "structuring")
#builder.add_edge("structuring", "post_generator")
builder.add_edge("understanding", "post_generator")
builder.add_edge("post_generator", "image_prompt")
# builder.add_edge("post_generator", "humanizer")
# builder.add_edge("humanizer", "image_prompt")

# builder.add_conditional_edges(
#     "image_prompt",
#     route_image,
#     {
#         "generate_image": "generate_image",
#         "markdown_writer": "markdown_writer"
#     }
# )
builder.add_edge("image_prompt", "generate_image")
builder.add_edge("generate_image", "save_image")
builder.add_edge("save_image", "markdown_writer")

builder.add_edge("markdown_writer", "drive_upload")
builder.add_edge("drive_upload", "validator")

builder.add_conditional_edges(
    "validator",
    route_validation,
    {
        "cleaner": "cleaner",
        END: END
    }
)

graph = builder.compile()

png_data = graph.get_graph().draw_mermaid_png()
with open("graph.png", "wb") as f:
    f.write(png_data)

# graph.invoke(download_google_doc)

def run_pipeline(service, file):
    raw_text = download_google_doc(service, file["id"])

    initial_state = {
    "raw_text": raw_text,
    "cleaned_text": None,
    "structured": None,
    "post": None,
    "image_prompt": None,
    "validation": None,
    "image_data": None,
    "image_path": None,
    "file_path": None,
    "drive_file_id": None,
    "drive_service": service,
    "drive_folder_id": None
}
    
    result = graph.invoke(initial_state)

    return result