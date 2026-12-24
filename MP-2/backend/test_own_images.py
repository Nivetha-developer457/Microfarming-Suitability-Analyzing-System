import argparse
from pathlib import Path

from ai.cnn_disease_model import analyze_plant_health_cnn

VALID_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def analyze_image_file(image_path: Path) -> dict:
    with image_path.open("rb") as f:
        image_bytes = f.read()
    return analyze_plant_health_cnn(image_bytes, user_plant_name="tomato")


def print_result(image_path: Path, result: dict) -> None:
    print("\n" + "=" * 80)
    print(f"Image: {image_path}")

    if not result:
        print("Result: Empty response")
        return

    if "error" in result:
        print(f"Status: ERROR")
        print(f"Error: {result.get('error')}")
        if result.get("message"):
            print(f"Message: {result.get('message')}")
        return

    print("Status: SUCCESS")
    print(f"Health Status: {result.get('healthStatus', 'N/A')}")
    print(f"Disease: {result.get('diseaseDetected', 'N/A')}")
    print(f"Type: {result.get('diseaseType', 'N/A')}")
    print(f"Confidence: {result.get('confidenceScore', 'N/A')}%")
    print(f"Model: {result.get('modelUsed', 'N/A')}")

    top_scores = result.get("topScores", {})
    if top_scores:
        print("Top Predictions:")
        for name, score in top_scores.items():
            print(f"  - {name}: {score}%")


def collect_images(folder: Path) -> list[Path]:
    images = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in VALID_EXTS]
    return sorted(images)


def pick_images_interactively() -> list[Path]:
    try:
        import tkinter as tk
        from tkinter import filedialog
    except Exception as e:
        raise RuntimeError(f"Tkinter is not available for file picker: {e}")

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    selected = filedialog.askopenfilenames(
        title="Select image(s) to test with tomato CNN model",
        filetypes=[
            ("Image Files", "*.jpg *.jpeg *.png *.webp *.bmp"),
            ("All Files", "*.*"),
        ],
    )

    root.destroy()

    if not selected:
        return []

    image_paths = [Path(path) for path in selected]
    return [path for path in image_paths if path.suffix.lower() in VALID_EXTS]


def main() -> None:
    parser = argparse.ArgumentParser(description="Test your own images with the trained tomato CNN model")
    parser.add_argument("--image", type=str, help="Path to one image file")
    parser.add_argument("--folder", type=str, help="Path to a folder of images")
    parser.add_argument("--pick", action="store_true", help="Open file picker and select image(s) manually")
    args = parser.parse_args()

    selected_modes = sum([bool(args.image), bool(args.folder), bool(args.pick)])
    if selected_modes == 0:
        parser.error("Provide one mode: --image or --folder or --pick")
    if selected_modes > 1:
        parser.error("Use only one mode at a time: --image or --folder or --pick")

    if args.pick:
        picked_images = pick_images_interactively()
        if not picked_images:
            print("No image selected.")
            return

        print(f"Selected {len(picked_images)} image(s) manually")
        success = 0
        failed = 0

        for image_file in picked_images:
            try:
                result = analyze_image_file(image_file)
                print_result(image_file, result)
                if result and "error" not in result:
                    success += 1
                else:
                    failed += 1
            except Exception as e:
                failed += 1
                print("\n" + "=" * 80)
                print(f"Image: {image_file}")
                print("Status: ERROR")
                print(f"Error: {e}")

        print("\n" + "=" * 80)
        print("Summary")
        print(f"Total: {len(picked_images)} | Success: {success} | Failed: {failed}")
        return

    if args.image:
        image_path = Path(args.image)
        if not image_path.exists() or not image_path.is_file():
            raise FileNotFoundError(f"Image not found: {image_path}")
        result = analyze_image_file(image_path)
        print_result(image_path, result)
        return

    folder_path = Path(args.folder)
    if not folder_path.exists() or not folder_path.is_dir():
        raise NotADirectoryError(f"Folder not found: {folder_path}")

    image_files = collect_images(folder_path)
    if not image_files:
        print(f"No images found in folder: {folder_path}")
        print("Supported: .jpg .jpeg .png .webp .bmp")
        return

    print(f"Found {len(image_files)} image(s) in: {folder_path}")
    success = 0
    failed = 0

    for image_file in image_files:
        try:
            result = analyze_image_file(image_file)
            print_result(image_file, result)
            if result and "error" not in result:
                success += 1
            else:
                failed += 1
        except Exception as e:
            failed += 1
            print("\n" + "=" * 80)
            print(f"Image: {image_file}")
            print("Status: ERROR")
            print(f"Error: {e}")

    print("\n" + "=" * 80)
    print("Summary")
    print(f"Total: {len(image_files)} | Success: {success} | Failed: {failed}")


if __name__ == "__main__":
    main()
