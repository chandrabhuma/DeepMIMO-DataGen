
import deepmimo as dm


def list_scenes(unique=True, verbose=True, filter=None):
    """
    Retrieve and optionally filter available DeepMIMO scenes.
    """

    scenes = dm.search()

    if unique:
        scenes = list(dict.fromkeys(scenes))

    if filter:
        keyword = filter.strip().lower()
        scenes = [
            scene for scene in scenes
            if keyword in scene.lower()
        ]

    if verbose:
        label = "Matching" if filter else "Available"
        print(f"{label} DeepMIMO scenes: {len(scenes)}\n")

        for index, scene in enumerate(scenes, start=1):
            print(f"{index:4d}. {scene}")

    return scenes


def select_scene():
    """
    Interactively select a DeepMIMO scene.

    Returns
    -------
    str or None
        Selected scene name, or None if cancelled.
    """

    print("=" * 55)
    print("          DeepMIMO Scene Selector")
    print("=" * 55)

    scenes = list_scenes(verbose=False)

    while True:

        print(f"\nTotal available scenes: {len(scenes)}")
        print("\nEnter a keyword to filter scenes.")
        print("Press Enter to display all scenes.")
        print("Type 'q' to exit.")

        keyword = input("\nFilter: ").strip()

        if keyword.lower() == "q":
            print("Scene selection cancelled.")
            return None

        if keyword:
            filtered = [
                scene for scene in scenes
                if keyword.lower() in scene.lower()
            ]
        else:
            filtered = scenes

        if not filtered:
            print("No matching scenes found. Try another keyword.")
            continue

        print(f"\nMatching scenes: {len(filtered)}\n")

        for index, scene in enumerate(filtered, start=1):
            print(f"{index:4d}. {scene}")

        print("\nEnter the scene number to select.")
        print("Enter 'b' to search again.")

        choice = input("\nSelect scene: ").strip()

        if choice.lower() == "b":
            continue

        if choice.lower() == "q":
            print("Scene selection cancelled.")
            return None

        try:
            index = int(choice)

            if 1 <= index <= len(filtered):
                selected_scene = filtered[index - 1]

                print("\nSelected scene:", selected_scene)

                return selected_scene

            print("Invalid number. Please select from the displayed list.")

        except ValueError:
            print("Please enter a valid number, 'b', or 'q'.")
