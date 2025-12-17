import os
import sys

# Add root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from omni_agent.execution.actions import ActionEngine
from omni_agent.vision.capture import ScreenCapture


def test_permissions():
    print("=== Testing Permissions ===")

    # Vision
    print("\n1. Testing Screen Recording Permission...")
    vision = ScreenCapture()
    if vision.check_permissions():
        print("   [PASS] Screen Recording seems allowed (pixels captured).")
    else:
        print(
            "   [FAIL] Screen Recording denied or failed. Please grant permission in System Settings."
        )

    # Execution
    print("\n2. Testing Accessibility Permission (Mouse Movement)...")
    actions = ActionEngine()
    if actions.check_permissions():
        print("   [PASS] Accessibility seems allowed (mouse moved).")
    else:
        print(
            "   [FAIL] Accessibility denied or failed. Please grant permission in System Settings."
        )

    print("\n=== Test Complete ===")
    print(
        "If any failed, go to System Settings > Privacy & Security and grant permissions to your Terminal or Python."
    )


if __name__ == "__main__":
    test_permissions()
    test_permissions()
