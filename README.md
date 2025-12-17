# Omni-Desktop-Agent Improvements & Capabilities

This document tracks the technical enhancements made to the agent, specifically regarding robust UI interaction on macOS.

## Key Improvements

### 1. Robust Clicking Mechanisms

We observed that standard `pyautogui.doubleClick()` was unreliable on macOS, often failing to open files or selecting templates in apps like PowerPoint. We implemented several fallback strategies:

- **Manual Time-Based Clicking:** Replaced standard double-click with a sequence of `Click -> Wait 0.12s -> Click`.
- **"Click + Enter" Strategy:** For maximum reliability when opening files or templates (e.g., "Blank Presentation"), the agent now executes:

  1. **Click** (to select/focus the item).
  2. **Wait 0.5s** (for selection to register).
  3. **Press Enter** (to trigger the open action).

  _Why?_ This relies on keyboard navigation which is less sensitive to timing than mouse events.

### 2. Native UI Inspection (Accessibility)

We integrated `pyobjc-framework-ApplicationServices` to allow the agent to:

- "See" the OS accessibility tree (AXUIElement).
- Find elements by text (Name, Description, Value) matching.
- Click precise coordinates of elements even if they moved.

### 3. GUI Feedback

- Added a floating Tkinter window ("Omni Agent") that stays on top.
- Shows real-time status: `SEEING`, `THINKING`, `ACTING` to give the user visibility into the agent's internal state.

### 4. Text Input

- Switched to **Clipboard-based typing** (Copy to clipboard -> `Cmd+V`).
- Solves issues with non-ASCII characters (e.g., Hebrew `אין כמו קרן`) and emojis, which standard keyboard simulation often mangles.

## Current Focus: PowerPoint Interaction

- **Goal:** Ensure text is typed strictly into the "Title" placeholder, not as a standard text box.
- **Solution:** We are identifying the specific Accessibility Role/Name for the "Click to add title" element to target it via `find_and_click` rather than blind clicking.
