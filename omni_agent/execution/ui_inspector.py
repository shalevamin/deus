import ApplicationServices as AS


class UIInspector:
    def __init__(self):
        pass

    def get_system_element(self):
        return AS.AXUIElementCreateSystemWide()

    def get_element_attribute(self, element, attribute):
        try:
            error, value = AS.AXUIElementCopyAttributeValue(element, attribute, None)
            if error == AS.kAXErrorSuccess:
                return value
        except Exception:
            pass
        return None

    def get_element_position(self, element):
        """Returns center (x, y) of the element."""
        try:
            # AXPosition is usually top-left
            period = 0
            pos_val = self.get_element_attribute(element, AS.kAXPositionAttribute)
            size_val = self.get_element_attribute(element, AS.kAXSizeAttribute)

            if pos_val and size_val:
                # Unpack AXValueRef
                # AXValueGetValue returns (bool, structure_value)
                # kAXValueTypeCGPoint = 1
                # kAXValueTypeCGSize = 2

                _, sys_pos = AS.AXValueGetValue(pos_val, AS.kAXValueTypeCGPoint, None)
                _, sys_size = AS.AXValueGetValue(size_val, AS.kAXValueTypeCGSize, None)

                # sys_pos is likely a CGPoint (x, y) or object with .x .y
                # sys_size is likely a CGSize (width, height)

                # Usually purely accessible as attributes in PyObjC structures
                x = sys_pos.x
                y = sys_pos.y
                w = sys_size.width
                h = sys_size.height

                center_x = x + w / 2
                center_y = y + h / 2
                return int(center_x), int(center_y)
        except Exception as e:
            print(f"Error getting pos: {e}")
        return None

    def get_running_apps(self):
        """Returns a list of running apps as AXUIElements."""
        from AppKit import NSWorkspace

        workspace = NSWorkspace.sharedWorkspace()
        apps = workspace.runningApplications()

        ax_apps = []
        for app in apps:
            pid = app.processIdentifier()
            ax_app = AS.AXUIElementCreateApplication(pid)
            ax_apps.append((app.localizedName(), ax_app))
        return ax_apps

    def find_element(self, query: str, target_app_name: str = None):
        """
        Finds a UI element by fuzzy matching its name/title/description against `query`.
        Returns element if found, else None.

        Args:
            query: The text to search for.
            target_app_name: (Optional) The name of the specific app to search in.
                             If None, defaults to the system's focused app.
        """
        target_element = None

        if target_app_name:
            # 1. Search for specific running app
            apps = self.get_running_apps()
            for name, ax_app in apps:
                # Fuzzy match app name
                if name and target_app_name.lower() in name.lower():
                    print(f"Targeting App: {name}")
                    target_element = ax_app
                    break

            if not target_element:
                print(
                    f"Target App '{target_app_name}' not found in running apps. Falling back to focused."
                )

        if not target_element:
            # 2. Fallback to System Focused App
            system = self.get_system_element()
            target_element = self.get_element_attribute(
                system, AS.kAXFocusedApplicationAttribute
            )

        if not target_element:
            print("No focusable application found.")
            return None

        app_name = self.get_element_attribute(target_element, AS.kAXTitleAttribute)
        print(f"Inspecting App: {app_name}")

        return self._search_recursive(target_element, query.lower(), depth=0)

    def _search_recursive(self, element, query_lower, depth):
        if depth > 50:  # Increased depth limit further
            return None

        # Check self
        title = self.get_element_attribute(element, AS.kAXTitleAttribute)
        desc = self.get_element_attribute(element, AS.kAXDescriptionAttribute)

        # Optimization: Don't recurse into menus unless needed (often huge)
        role = self.get_element_attribute(element, AS.kAXRoleAttribute)
        if role == "AXMenuBar":
            return None

        found = False
        is_short = len(query_lower) < 3

        if title:
            t_low = title.lower()
            if is_short:
                if t_low == query_lower:
                    found = True
            else:
                if query_lower in t_low:
                    found = True

        if not found and desc:
            d_low = desc.lower()
            if is_short:
                if d_low == query_lower:
                    found = True
            else:
                if query_lower in d_low:
                    found = True

        if found:
            print(f"Found Match: '{title}' (desc: '{desc}')")
            return element

        # Check children
        children = self.get_element_attribute(element, AS.kAXChildrenAttribute)
        if children:
            for child in children:
                res = self._search_recursive(child, query_lower, depth + 1)
                if res:
                    return res
        return None
