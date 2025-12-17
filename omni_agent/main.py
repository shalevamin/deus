import json
import time
import traceback

from omni_agent.ai.llm import AIEngine
from omni_agent.execution.actions import ActionEngine
from omni_agent.execution.safety import SafetyManager, stop_event
from omni_agent.ui.gui import AgentGUI
from omni_agent.vision.capture import ScreenCapture


class OmniAgent:
    def __init__(self):
        self.safety = SafetyManager()
        self.capture = ScreenCapture()
        self.actions = ActionEngine()
        self.ai = AIEngine()

    def start_gui(self):
        # We pass the 'task_runner' method which the GUI calls when "Run" is clicked
        self.gui = AgentGUI(self.task_runner)
        self.gui.run()

    def task_runner(self, user_request: str, gui: AgentGUI):
        """
        The background thread entry point.
        1. Planning Phase
        2. Execution Loop
        """
        print(f"[STATUS] Task Started: {user_request}")

        # 1. PLANNING
        try:
            gui.update_status("THINKING: Planning task...")
            plan = self.ai.plan_task(user_request)
            gui.update_checklist(plan)
            print(f"[PLAN] Generated: {plan}")
        except Exception as e:
            print(f"[ERROR] Planning failed: {e}")
            gui.update_status("Error: Planning failed.")
            gui.reset_ui()
            return

        # 2. EXECUTION
        gui.update_status("Starting execution...")
        history = [
            {
                "role": "system",
                "content": f"The user wants: {user_request}. You have generated this plan: {json.dumps(plan)}. Execute it step by step.",
            }
        ]

        step_count = 0
        max_steps = 30

        while not stop_event.is_set() and step_count < max_steps:
            try:
                # A. Safety Check
                gui.update_status("SAFETY: Checking...")
                self.safety.check_failsafe()
                if stop_event.is_set():
                    break

                # B. See
                gui.update_status("SEEING: Capturing screen...")
                screenshot_b64 = self.capture.capture_screen()

                # C. Think
                gui.update_status("THINKING: Analyzing...")
                decision = self.ai.get_decision(screenshot_b64, user_request, history)

                # Update history
                history.append(decision)

                # Process Tool Calls
                if decision.tool_calls:
                    for tool_call in decision.tool_calls:
                        func_name = tool_call.function.name
                        args_str = tool_call.function.arguments
                        args = json.loads(args_str)

                        gui.update_status(f"ACTING: {func_name}...")
                        print(f"Executing: {func_name}({args_str})")

                        result = "Success"
                        try:
                            if func_name == "open_app":
                                self.actions.open_app(**args)
                            elif func_name == "mouse_click":
                                self.actions.mouse_click(**args)
                            elif func_name == "type_text":
                                self.actions.type_text(**args)
                            elif func_name == "keyboard_shortcut":
                                self.actions.keyboard_shortcut(**args)
                            elif func_name == "find_and_click":
                                found = self.actions.find_and_click(**args)
                                if not found:
                                    result = "Element not found"
                            else:
                                result = "Unknown tool"
                        except Exception as e:
                            print(f"[ERROR] Executing {func_name}: {e}")
                            result = f"Error: {e}"
                            traceback.print_exc()

                        # Feed result back to AI
                        history.append(
                            {
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "content": result,
                            }
                        )

                        # Brief pause for UI update
                        time.sleep(1.0)
                else:
                    # AI just spoke message
                    content = decision.content
                    if content:
                        print(f"AI: {content}")
                        gui.update_status("WAITING: No action needed.")
                        # If AI is chatty and not doing anything, maybe it's done?
                        # For now just wait.
                        time.sleep(2)

                step_count += 1

            except KeyboardInterrupt:
                stop_event.set()
            except Exception as e:
                print(f"[CRASH] Loop error: {e}")
                traceback.print_exc()
                stop_event.set()

        gui.update_status("Task Finished or Stopped.")
        gui.reset_ui()
        print("Agent loop finished.")
