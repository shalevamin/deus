from openai import OpenAI

from omni_agent.config import OPENAI_API_KEY


class AIEngine:
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "open_app",
                    "description": "Opens a desktop application by name (e.g., 'Safari', 'Calculator').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "app_name": {
                                "type": "string",
                                "description": "Name of the app to open.",
                            }
                        },
                        "required": ["app_name"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "find_and_click",
                    "description": "Find a UI element by approximate text matches (e.g. 'Search', 'OK', 'Chrome') and click it accurately. Use this when visual clicking is unreliable.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "element_name": {
                                "type": "string",
                                "description": "Text or description of the UI element to find.",
                            },
                            "click_type": {
                                "type": "string",
                                "enum": ["single", "double", "right"],
                                "description": "Type of click. Default is 'single'. Use 'double' for opening files/templates.",
                            },
                        },
                        "required": ["element_name"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "mouse_click",
                    "description": "Moves the mouse to specific coordinates and clicks. Use only if 'find_and_click' is not suitable.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "x": {
                                "type": "integer",
                                "description": "X coordinate on the screenshot.",
                            },
                            "y": {
                                "type": "integer",
                                "description": "Y coordinate on the screenshot.",
                            },
                            "click_type": {
                                "type": "string",
                                "enum": ["single", "double", "right"],
                                "description": "Type of click.",
                            },
                            "explanation": {
                                "type": "string",
                                "description": "Why you are clicking here.",
                            },
                        },
                        "required": ["x", "y"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "type_text",
                    "description": "Types text at the current cursor location.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "The text to type.",
                            },
                            "submit": {
                                "type": "boolean",
                                "description": "Whether to press Enter after typing.",
                            },
                        },
                        "required": ["text"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "keyboard_shortcut",
                    "description": "Performs a keyboard shortcut.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "shortcut": {
                                "type": "string",
                                "description": "The shortcut key combination (e.g. 'command+c').",
                            }
                        },
                        "required": ["shortcut"],
                    },
                },
            },
        ]

    def get_decision(self, screenshot_base64: str, user_request: str, history: list):
        """
        Sends the screenshot and context to GPT-4o to get the next action.
        """
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a computer control agent. You view the screen and execute actions to fulfill the user's request. "
                    "You MUST use the provided tools to interact with the computer. "
                    "The screen resolution is effectively 1366x768 for your coordinates.\n\n"
                    "IMPORTANT TIPS:\n"
                    "1. If opening a file, folder, or selecting a template (like 'Blank Document'), use 'click_type': 'double'. "
                    "   (This now performs a Click+Enter sequence for reliability).\n"
                    "2. For 'Click to add title' (PowerPoint) or similar placeholders: If 'find_and_click' fails, "
                    "   IMMEDIATELY fallback to 'mouse_click' using the visual text.\n"
                    "3. If 'find_and_click' fails to find text, fallback to 'mouse_click' with coordinates, or use 'keyboard_shortcut' "
                    "   (e.g., 'enter' to confirm selection).\n"
                    "4. When finding elements, exact text matches are best.\n"
                    "5. VERIFY ACTIONS: After typing text or performing a major action (like saving/submitting), "
                    "   you MUST wait for the next turn to visually verify the result. "
                    "   Do NOT assume an action succeeded just because you sent the command. "
                    "   Check if the text actually appeared or the window changed.\n"
                    "6. CONTENT GENERATION: When the user asks to write content (articles, emails, etc.), "
                    "   ensure it is substantial. For articles or essays, AIM FOR A MINIMUM OF 200 WORDS "
                    "   unless the user specifies otherwise. Do not write short summaries."
                ),
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"User Request: {user_request}\nHistory: {history}",
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{screenshot_base64}",
                            "detail": "high",
                        },
                    },
                ],
            },
        ]

        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            tools=self.tools,
            tool_choice="auto",  # Let model decide if it needs to act or just talk (though spec says tools only basically)
        )

        return response.choices[0].message

        return response.choices[0].message

    def plan_task(self, user_request: str) -> list[str]:
        """
        Generates a high-level checklist for the given task.
        """
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a planning module for a computer control agent. "
                    "Break down the user's request into a concise, numbered checklist of steps (3-6 steps max). "
                    "Each step should be a single imperative sentence. "
                    "Do not include any preamble or postscript. Just the list."
                    "\nExample Output:\n"
                    "1. Open Safari\n"
                    "2. Navigate to google.com\n"
                    "3. Search for 'OpenAI'"
                ),
            },
            {
                "role": "user",
                "content": f"Task: {user_request}",
            },
        ]

        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
        )

        text = response.choices[0].message.content.strip()
        # Parse the numbered list
        steps = []
        for line in text.split("\n"):
            clean = line.strip()
            # Remove leading number (e.g. "1. ")
            if clean and (clean[0].isdigit() or clean.startswith("-")):
                # Find first space
                parts = clean.split(" ", 1)
                if len(parts) > 1:
                    steps.append(parts[1])
                else:
                    steps.append(clean)
            elif clean:
                steps.append(clean)

        return steps
