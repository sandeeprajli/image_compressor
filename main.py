import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image

SUPPORTED_EXT = (".jpg", ".jpeg", ".png", ".webp")


class ImageCompressor:
    def __init__(self, root):
        self.root = root
        self.root.title("Bulk Image Compressor")
        self.root.geometry("700x620")
        self.root.resizable(False, False)

        self.input_folder = ""
        self.output_folder = ""
        self.processing = False

        self._build_ui()

    # ---------------------------------------------------------------- UI
    def _build_ui(self):
        pad = {"padx": 15, "pady": 5}

        # ---- Input Folder ----
        tk.Label(self.root, text="Input Folder:", font=("Arial", 12, "bold")).pack(anchor="w", **pad)
        input_frame = tk.Frame(self.root)
        input_frame.pack(fill="x", **pad)

        self.input_var = tk.StringVar(value="No folder selected")
        tk.Label(input_frame, textvariable=self.input_var, anchor="w",
                 relief="sunken", padx=5).pack(side="left", fill="x", expand=True)
        tk.Button(input_frame, text="Browse", command=self._select_input,
                  font=("Arial", 11)).pack(side="right", padx=(10, 0))

        # ---- Output Folder ----
        tk.Label(self.root, text="Output Folder (optional):", font=("Arial", 12, "bold")).pack(anchor="w", **pad)
        output_frame = tk.Frame(self.root)
        output_frame.pack(fill="x", **pad)

        self.output_var = tk.StringVar(value="Default: <input_folder>_compressed")
        tk.Label(output_frame, textvariable=self.output_var, anchor="w",
                 relief="sunken", padx=5).pack(side="left", fill="x", expand=True)
        tk.Button(output_frame, text="Browse", command=self._select_output,
                  font=("Arial", 11)).pack(side="right", padx=(10, 0))

        # ---- Separator ----
        ttk.Separator(self.root, orient="horizontal").pack(fill="x", pady=10, padx=15)

        # ---- Compression Mode ----
        tk.Label(self.root, text="Compression Mode:", font=("Arial", 12, "bold")).pack(anchor="w", **pad)

        self.mode_var = tk.StringVar(value="quality")
        modes_frame = tk.Frame(self.root)
        modes_frame.pack(fill="x", **pad)

        modes = [
            ("JPEG Quality", "quality"),
            ("Max Resolution (px)", "resolution"),
            ("Target File Size (KB)", "filesize"),
            ("Scale by Percentage", "scale"),
        ]
        for text, val in modes:
            tk.Radiobutton(modes_frame, text=text, variable=self.mode_var,
                           value=val, font=("Arial", 11),
                           command=self._update_options).pack(anchor="w")

        # ---- Options Frame ----
        self.options_frame = tk.Frame(self.root)
        self.options_frame.pack(fill="x", **pad)

        # Quality slider
        self.quality_var = tk.IntVar(value=80)
        # Resolution entries
        self.max_w_var = tk.StringVar(value="2560")
        self.max_h_var = tk.StringVar(value="1440")
        # Target size
        self.target_kb_var = tk.StringVar(value="500")
        # Scale percentage
        self.scale_var = tk.StringVar(value="50")

        self._update_options()

        # ---- Separator ----
        ttk.Separator(self.root, orient="horizontal").pack(fill="x", pady=10, padx=15)

        # ---- Compress Button ----
        self.compress_btn = tk.Button(self.root, text="Compress All Images",
                                      command=self._start_compress,
                                      font=("Arial", 13, "bold"), bg="#4CAF50", fg="white",
                                      height=2, width=25)
        self.compress_btn.pack(pady=5)

        # ---- Progress ----
        self.progress_var = tk.StringVar(value="")
        tk.Label(self.root, textvariable=self.progress_var, font=("Arial", 11)).pack()

        self.progress_bar = ttk.Progressbar(self.root, length=600, mode="determinate")
        self.progress_bar.pack(pady=5, padx=15)

    # -------------------------------------------------------- Options UI
    def _update_options(self):
        # Clear current options
        for w in self.options_frame.winfo_children():
            w.destroy()

        mode = self.mode_var.get()

        if mode == "quality":
            tk.Label(self.options_frame, text="JPEG Quality (1–100):",
                     font=("Arial", 11)).pack(side="left")
            tk.Scale(self.options_frame, from_=1, to=100, orient="horizontal",
                     variable=self.quality_var, length=300).pack(side="left", padx=10)

        elif mode == "resolution":
            tk.Label(self.options_frame, text="Max Width:",
                     font=("Arial", 11)).pack(side="left")
            tk.Entry(self.options_frame, textvariable=self.max_w_var,
                     width=8, font=("Arial", 11)).pack(side="left", padx=5)
            tk.Label(self.options_frame, text="Max Height:",
                     font=("Arial", 11)).pack(side="left", padx=(15, 0))
            tk.Entry(self.options_frame, textvariable=self.max_h_var,
                     width=8, font=("Arial", 11)).pack(side="left", padx=5)

        elif mode == "filesize":
            tk.Label(self.options_frame, text="Target size per image (KB):",
                     font=("Arial", 11)).pack(side="left")
            tk.Entry(self.options_frame, textvariable=self.target_kb_var,
                     width=8, font=("Arial", 11)).pack(side="left", padx=10)

        elif mode == "scale":
            tk.Label(self.options_frame, text="Scale to (% of original):",
                     font=("Arial", 11)).pack(side="left")
            tk.Entry(self.options_frame, textvariable=self.scale_var,
                     width=8, font=("Arial", 11)).pack(side="left", padx=10)
            tk.Label(self.options_frame, text="%",
                     font=("Arial", 11)).pack(side="left")

    # ---------------------------------------------------- Folder Selection
    def _select_input(self):
        folder = filedialog.askdirectory(parent=self.root, title="Select Input Folder")
        if folder:
            self.input_folder = folder
            self.input_var.set(folder)

    def _select_output(self):
        folder = filedialog.askdirectory(parent=self.root, title="Select Output Folder")
        if folder:
            self.output_folder = folder
            self.output_var.set(folder)

    # ---------------------------------------------------- Compression Logic
    def _get_output_folder(self):
        if self.output_folder:
            return self.output_folder
        return self.input_folder + "_compressed"

    def _start_compress(self):
        if self.processing:
            return

        if not self.input_folder:
            messagebox.showwarning("Warning", "Please select an input folder first.")
            return

        # Validate options
        mode = self.mode_var.get()
        try:
            if mode == "resolution":
                int(self.max_w_var.get())
                int(self.max_h_var.get())
            elif mode == "filesize":
                val = int(self.target_kb_var.get())
                if val <= 0:
                    raise ValueError
            elif mode == "scale":
                val = int(self.scale_var.get())
                if val <= 0 or val > 100:
                    raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values for compression options.")
            return

        # Gather image files
        files = sorted(
            f for f in os.listdir(self.input_folder)
            if f.lower().endswith(SUPPORTED_EXT)
        )
        if not files:
            messagebox.showinfo("Info", "No supported images found in the selected folder.")
            return

        out_dir = self._get_output_folder()
        os.makedirs(out_dir, exist_ok=True)

        self.processing = True
        self.compress_btn.config(state="disabled")
        self.progress_bar["maximum"] = len(files)
        self.progress_bar["value"] = 0

        # Run in a thread so UI doesn't freeze
        thread = threading.Thread(target=self._process_all, args=(files, out_dir), daemon=True)
        thread.start()

    def _process_all(self, files, out_dir):
        mode = self.mode_var.get()
        success = 0
        errors = 0

        for i, filename in enumerate(files):
            input_path = os.path.join(self.input_folder, filename)
            output_filename = os.path.splitext(filename)[0] + ".jpg"
            output_path = os.path.join(out_dir, output_filename)

            self.root.after(0, self._update_progress, i, len(files), filename)

            try:
                img = Image.open(input_path)
                img.load()

                if img.mode in ("RGBA", "P", "LA", "I", "CMYK"):
                    img = img.convert("RGB")

                if mode == "quality":
                    self._compress_quality(img, output_path)
                elif mode == "resolution":
                    self._compress_resolution(img, output_path)
                elif mode == "filesize":
                    self._compress_filesize(img, output_path)
                elif mode == "scale":
                    self._compress_scale(img, output_path)

                img.close()
                success += 1
            except Exception as e:
                errors += 1
                print(f"Error processing {filename}: {e}")

        self.root.after(0, self._done, success, errors, out_dir)

    def _compress_quality(self, img, output_path):
        quality = self.quality_var.get()
        img.save(output_path, "JPEG", optimize=True, quality=quality)

    def _compress_resolution(self, img, output_path):
        max_w = int(self.max_w_var.get())
        max_h = int(self.max_h_var.get())
        quality = self.quality_var.get()

        if img.width > max_w or img.height > max_h:
            img = img.copy()
            img.thumbnail((max_w, max_h))

        img.save(output_path, "JPEG", optimize=True, quality=quality)

    def _compress_filesize(self, img, output_path):
        """Iteratively lower JPEG quality until file size is under target KB."""
        target_bytes = int(self.target_kb_var.get()) * 1024

        # Start from quality 95, step down until target met
        for q in range(95, 4, -5):
            img.save(output_path, "JPEG", optimize=True, quality=q)
            if os.path.getsize(output_path) <= target_bytes:
                return

        # Last resort: resize down and try again
        img_copy = img.copy()
        for scale in (75, 50, 30, 20):
            new_w = int(img.width * scale / 100)
            new_h = int(img.height * scale / 100)
            resized = img_copy.resize((new_w, new_h), Image.LANCZOS)
            resized.save(output_path, "JPEG", optimize=True, quality=10)
            if os.path.getsize(output_path) <= target_bytes:
                resized.close()
                img_copy.close()
                return
            resized.close()
        img_copy.close()

    def _compress_scale(self, img, output_path):
        scale = int(self.scale_var.get())
        quality = self.quality_var.get()

        new_w = int(img.width * scale / 100)
        new_h = int(img.height * scale / 100)
        resized = img.resize((new_w, new_h), Image.LANCZOS)
        resized.save(output_path, "JPEG", optimize=True, quality=quality)
        resized.close()

    # ----------------------------------------------------------- Progress
    def _update_progress(self, i, total, filename):
        self.progress_bar["value"] = i + 1
        self.progress_var.set(f"[{i + 1}/{total}]  Processing: {filename}")

    def _done(self, success, errors, out_dir):
        self.processing = False
        self.compress_btn.config(state="normal")
        self.progress_var.set(f"Done! {success} images saved, {errors} errors.")
        messagebox.showinfo("Complete",
                            f"Compression finished!\n\n"
                            f"✔ {success} images saved\n"
                            f"✘ {errors} errors\n\n"
                            f"Output: {out_dir}")


if __name__ == "__main__":
    root = tk.Tk()
    ImageCompressor(root)
    root.mainloop()
