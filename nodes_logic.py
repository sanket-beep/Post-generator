from drive_operations import upload_to_drive, create_drive_folder
from langchain_openai import ChatOpenAI
from typing import TypedDict, Optional
from langgraph.graph import END
from pydantic import BaseModel
from dotenv import load_dotenv
from datetime import datetime
from openai import OpenAI
from typing import List
import base64
import os

POSTS_DIR = "Posts"
READY_FOLDER = "15Mi4TiMCG9c4dHm9itYliTlnQRTwhMXr"
POSTS_FOLDER = "1L8XKdNWhwm2RaswBiacyZ_satcCIGgj5"
POSTED_FOLDER = "1OwdhTjUe5NJ7Ol2yorP8gcq5oo-_7u7r"

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini")
client = OpenAI()

class UnderstandingOutput(BaseModel):
    topic: str
    key_points: List[str]
    
class PostOutput(BaseModel):
    hook: str
    insight: str
    key_points: List[str]
    opinion: str
    closing: str
    
class ImagePromptOutput(BaseModel):
    prompt: str
    style: str
    
class ValidationOutput(BaseModel):
    is_valid: bool
    reason: str

class GraphState(TypedDict):
    raw_text: str
    cleaned_text: Optional[str]
    structured: Optional[UnderstandingOutput]
    post: Optional[PostOutput]
    image_prompt: Optional[ImagePromptOutput]
    validation: Optional[ValidationOutput]
    image_data: Optional[str]
    image_path: Optional[str]
    file_path: Optional[str]
    drive_file_id: Optional[str]
    drive_service: Optional[any]
    drive_folder_id: Optional[str]
    
def cleaner_node(state: GraphState):
    text = state["raw_text"]
    cleaned = " ".join(text.split())
    
    return {**state, "cleaned_text": cleaned}

def understanding_node(state: GraphState):

    structured_llm = llm.with_structured_output(
        UnderstandingOutput
    )

    prompt = f"""
    Extract the main topic and key ideas.

    Text:
    {state['cleaned_text']}
    """

    response = structured_llm.invoke(prompt)


    return {
        **state,
        "structured": response
    }

def structuring_node(state: GraphState):

    data = state["structured"]

    structured = {
        "title": data.topic,
        "points": data.key_points
    }

    return {
        **state,
        "structured": structured
    }

def post_generator_node(state):
    structured_llm = llm.with_structured_output(
        PostOutput
    )
    
    data = state["structured"]

    prompt = f"""
    Write a high-quality LinkedIn post.

    Topic: {data.topic}
    Points: {data.key_points}

    Rules:
    - Start with a strong hook (1-2 lines)
    - Keep sentences short
    - Use line breaks
    - Add slight opinion
    - No emojis
    - No hashtags
    - End with a thought-provoking line

    Format example:

    Hook

    Insight explanation

    Key points:
    - ...
    - ...

    Opinion

    Closing line
    """

    response = structured_llm.invoke(prompt)

    return {**state, "post": response}

def image_prompt_node(state):

    structured_llm = llm.with_structured_output(
        ImagePromptOutput
    )

    data = state["structured"]

    prompt = f"""
    Create a visual generation prompt.

    Topic:
    {data.topic}

    Key points:
    {data.key_points}
    """

    response = structured_llm.invoke(prompt)

    return {
        **state,
        "image_prompt": response
    }

def validator_node(state):

    structured_llm = llm.with_structured_output(
        ValidationOutput
    )

    post = state["post"]

    prompt = f"""
    Validate this LinkedIn post.

    Requirements:
    - must be readable
    - must not be too short
    - should sound human

    Post:

    Hook:
    {post.hook}

    Insight:
    {post.insight}

    Opinion:
    {post.opinion}

    Closing:
    {post.closing}
    """

    response = structured_llm.invoke(prompt)

    return {
        **state,
        "validation": response
    }

def route_validation(state):
    return END if state["validation"].is_valid else "cleaner"

def generate_image_node(state):
    prompt = state["image_prompt"].prompt

    print("IMAGE PROMPT:", prompt)

    try:
        response = client.images.generate(
            model="gpt-image-1",
            prompt=prompt,
            size="1024x1024"
        )

        print("IMAGE RESPONSE RECEIVED")

        image_base64 = response.data[0].b64_json

        if image_base64:
            print("IMAGE GENERATED SUCCESSFULLY")

        return {
            **state,
            "image_data": image_base64
        }

    except Exception as e:
        print("IMAGE GENERATION FAILED")
        print(e)

        return {
            **state,
            "image_data": None
        }
    
def save_image_node(state):
    image_data = state.get("image_data")

    if not image_data:
        print("NO IMAGE DATA FOUND")
        return state

    os.makedirs(POSTS_DIR, exist_ok=True)

    title = state["structured"].topic

    filename = title.lower().replace(" ", "_")[:50]

    image_path = os.path.join(
        POSTS_DIR,
        f"{filename}.png"
    )

    with open(image_path, "wb") as f:
        f.write(base64.b64decode(image_data))

    print("IMAGE SAVED:", image_path)

    return {
        **state,
        "image_path": image_path
    }

def should_generate_image(state):

    topic = state["structured"].topic

    keywords = [
        "architecture",
        "workflow",
        "system",
        "flow",
        "agent",
        "pipeline"
    ]

    return any(
        k in topic.lower()
        for k in keywords
    )

def route_image(state):
    return "generate_image"

def humanizer_node(state):
    prompt = f"""
    Improve this LinkedIn post to sound more natural and human.

    Post:
    {state['post']}

    Rules:
    - Remove robotic tone
    - Keep it simple
    - Improve flow
    """

    response = llm.invoke(prompt)

    return {**state, "post": response.content}

def contrarian_node(state):
    prompt = f"""
    Add a contrarian angle to this idea:

    {state['structured']}

    Make it slightly bold but reasonable.
    """

    response = llm.invoke(prompt)

    state["structured"]["contrarian"] = response.content
    return state

def drive_upload_node(state):

    service = state["drive_service"]

    title = (
        state["structured"]
        .topic
        .lower()
        .replace(" ", "_")
        .replace("/", "_")
    )[:50]

    # Create subfolder

    subfolder_id = create_drive_folder(
        service,
        title,
        POSTS_FOLDER
    )

    # Upload markdown

    upload_to_drive(
        service,
        state["file_path"],
        subfolder_id,
        mime_type="text/markdown"
    )

    # Upload image if exists

    if state.get("image_path"):

        upload_to_drive(
            service,
            state["image_path"],
            subfolder_id,
            mime_type="image/png"
        )

    print("UPLOADED TO DRIVE")

    return {
        **state,
        "drive_folder_id": subfolder_id
    }

def markdown_writer_node(state):

    os.makedirs(POSTS_DIR, exist_ok=True)

    structured = state["structured"]
    post = state["post"]

    title = structured.topic

    filename = (
        title.lower()
        .replace(" ", "_")
        .replace("/", "_")
    )[:50]

    filepath = os.path.join(
        POSTS_DIR,
        f"{filename}.md"
    )

    # Build post text

    post_text = f"""
{post.hook}

{post.insight}

## Key Points
"""

    for point in post.key_points:
        post_text += f"\n- {point}"

    post_text += f"""

{post.opinion}

{post.closing}
"""

    # Image section

    image_markdown = ""

    if state.get("image_path"):

        image_filename = os.path.basename(
            state["image_path"]
        )

        image_markdown = f"""
## Generated Image

![Generated Image]({image_filename})
"""

    # Final markdown content

    content = f"""# {title}

{post_text}

{image_markdown}

## Metadata

Generated on: {datetime.now()}
"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return {
        **state,
        "file_path": filepath
    }