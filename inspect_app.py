import subprocess
import time

import ApplicationServices as AS

from omni_agent.execution.ui_inspector import UIInspector


def dump_hierarchy(element, depth=0):
    if depth > 5:
        return

    inspector = UIInspector()

    # Check if element is valid
    if not element:
        return

    try:
        title = (
            inspector.get_element_attribute(element, AS.kAXTitleAttribute) or "NoTitle"
        )
        desc = (
            inspector.get_element_attribute(element, AS.kAXDescriptionAttribute)
            or "NoDesc"
        )
        role = inspector.get_element_attribute(element, AS.kAXRoleAttribute) or "NoRole"

        indent = "  " * depth
        print(f"{indent}- Role: {role} | Title: '{title}' | Desc: '{desc}'")

        children = inspector.get_element_attribute(element, AS.kAXChildrenAttribute)
        if children:
            for child in children:
                dump_hierarchy(child, depth + 1)
    except Exception as e:
        print(f"Error inspecting element: {e}")


print("Opening PowerPoint...")
subprocess.run(
    ["osascript", "-e", 'tell application "Microsoft PowerPoint" to activate']
)
time.sleep(5)

print("Inspecting...")
inspector = UIInspector()
system = inspector.get_system_element()
focused_app = inspector.get_element_attribute(system, AS.kAXFocusedApplicationAttribute)

if focused_app:
    name = inspector.get_element_attribute(focused_app, AS.kAXTitleAttribute)
    print(f"Focused App: {name}")
    dump_hierarchy(focused_app)
else:
    print("No focused app.")
