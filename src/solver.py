import asyncio
from pydantic import BaseModel, Field
import os
from src.llms.messages import get_next_message_openrouter
from src.llms.models import Model
import re
import ast
from src.viz import base64_from_grid

# Check if OPENAI_API_KEY is set, if not, set it to a default value
if "OPENAI_API_KEY" not in os.environ:
    os.environ["OPENAI_API_KEY"] = "dummy_key"


class Message(BaseModel):
    role: str
    content: str


class OpenAIRequest(BaseModel):
    model: str
    messages: list[Message]
    api_key: str = Field(..., alias="api_key")


async def solve_puzzle(request: OpenAIRequest):
    try:
        # Convert Pydantic models to dictionaries
        messages_dict = [msg.model_dump() for msg in request.messages]

        # Process messages to include images for grids
        processed_messages = []
        for msg in messages_dict:
            # Use regex to find all occurrences of grid-like structures
            grid_pattern = re.compile(r"(\[\[.*\]\])", re.DOTALL)

            content = msg["content"]
            parts = []
            last_end = 0

            for match in grid_pattern.finditer(content):
                start, end = match.span()
                # Add text part before the grid
                if start > last_end:
                    parts.append({"type": "text", "text": content[last_end:start]})

                # Extract and process the grid
                grid_str = match.group(1)
                try:
                    grid = ast.literal_eval(grid_str.replace("\n", "").replace(" ", ""))
                    base64_image = base64_from_grid(grid)
                    parts.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}})
                except (SyntaxError, ValueError) as e:
                    # If parsing fails, treat it as text
                    parts.append({"type": "text", "text": grid_str})

                last_end = end

            # Add remaining text part
            if last_end < len(content):
                parts.append({"type": "text", "text": content[last_end:]})

            processed_messages.append({"role": msg["role"], "content": parts})

        # Replace the original messages with the processed ones
        final_messages = processed_messages

        response = await get_next_message_openrouter(
            model=Model(request.model),
            inputs=final_messages,
            api_key=request.api_key,
        )
        return response
    except Exception as e:
        return str(e)


if __name__ == "__main__":
    # Example usage:
    async def main():
        # Replace with your actual API key
        api_key = os.environ.get("OPENROUTER_API_KEY", "YOUR_API_KEY")

        if api_key == "YOUR_API_KEY":
            print("Please set the OPENROUTER_API_KEY environment variable.")
            return

        sample_request = OpenAIRequest(
            model="openrouter/auto",
            messages=[
                {"role": "system", "content": "You are an expert puzzle solver."},
                {
                    "role": "user",
                    "content": "Solve this puzzle: [[1, 2, 3], [4, 5, 6]]",
                },
            ],
            api_key=api_key,
        )

        result = await solve_puzzle(sample_request)
        print(result)

    asyncio.run(main())
