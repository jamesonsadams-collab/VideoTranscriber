"""Drag-and-drop video-to-text transcriber using local Whisper (faster-whisper)."""
import os
import queue
import threading
import traceback

import tkinter as tk
from tkinter import filedialog, ttk

from tkinterdnd2 import DND_FILES, TkinterDnD

VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm"}
MODEL_SIZES = ["tiny", "base", "small", "medium"]


def find_videos(folder):
    found = []
    for root, _dirs, files in os.walk(folder):
        for name in files:
            if os.path.splitext(name)[1].lower() in VIDEO_EXTENSIONS:
                found.append(os.path.join(root, name))
    found.sort()
    return found


def transcript_path_for(video_path, source_folder):
    rel = os.path.relpath(video_path, source_folder)
    rel_txt = os.path.splitext(rel)[0] + ".txt"
    return os.path.join(source_folder, "Transcripts", rel_txt)


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Transcriber")
        self.root.geometry("560x480")
        self.model = None
        self.model_size_loaded = None
        self.log_queue = queue.Queue()
        self.worker_running = False

        self._build_ui()
        self.root.after(100, self._poll_log_queue)

    def _build_ui(self):
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="Model:").pack(side="left")
        self.model_var = tk.StringVar(value="small")
        model_menu = ttk.OptionMenu(top, self.model_var, "small", *MODEL_SIZES)
        model_menu.pack(side="left", padx=(5, 15))

        ttk.Button(top, text="Browse Folder...", command=self._browse).pack(side="left")

        self.drop_zone = tk.Label(
            self.root,
            text="Drag a folder of video files here",
            relief="ridge",
            borderwidth=2,
            bg="#f0f0f0",
            fg="#333333",
            height=5,
        )
        self.drop_zone.pack(fill="x", padx=10, pady=10)
        self.drop_zone.drop_target_register(DND_FILES)
        self.drop_zone.dnd_bind("<<Drop>>", self._on_drop)

        self.status_var = tk.StringVar(value="Idle")
        ttk.Label(self.root, textvariable=self.status_var).pack(anchor="w", padx=10)

        self.progress = ttk.Progressbar(self.root, mode="determinate")
        self.progress.pack(fill="x", padx=10, pady=(0, 10))

        log_frame = ttk.Frame(self.root)
        log_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.log_text = tk.Text(log_frame, wrap="word", state="disabled")
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        self.log_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _browse(self):
        folder = filedialog.askdirectory(title="Select a folder of videos")
        if folder:
            self._start_processing(folder)

    def _on_drop(self, event):
        paths = self.root.tk.splitlist(event.data)
        if not paths:
            return
        folder = paths[0]
        if not os.path.isdir(folder):
            folder = os.path.dirname(folder)
        self._start_processing(folder)

    def _log(self, message):
        self.log_queue.put(message)

    def _poll_log_queue(self):
        while True:
            try:
                message = self.log_queue.get_nowait()
            except queue.Empty:
                break
            self.log_text.configure(state="normal")
            self.log_text.insert("end", message + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        self.root.after(100, self._poll_log_queue)

    def _start_processing(self, folder):
        if self.worker_running:
            self._log("Already processing a folder — please wait for it to finish.")
            return
        videos = find_videos(folder)
        if not videos:
            self._log(f"No video files found in {folder}")
            return
        self.worker_running = True
        self.progress["value"] = 0
        self.progress["maximum"] = len(videos)
        self.status_var.set(f"Processing 0 / {len(videos)}")
        thread = threading.Thread(
            target=self._process_folder, args=(folder, videos), daemon=True
        )
        thread.start()

    def _ensure_model(self, model_size):
        if self.model is None or self.model_size_loaded != model_size:
            from faster_whisper import WhisperModel

            self._log(f"Loading '{model_size}' model (first use downloads it, needs internet)...")
            self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
            self.model_size_loaded = model_size
            self._log("Model ready.")

    def _process_folder(self, folder, videos):
        try:
            model_size = self.model_var.get()
            self._ensure_model(model_size)
            for i, video_path in enumerate(videos, start=1):
                name = os.path.basename(video_path)
                self._log(f"Transcribing: {name}")
                try:
                    out_path = transcript_path_for(video_path, folder)
                    os.makedirs(os.path.dirname(out_path), exist_ok=True)
                    segments, _info = self.model.transcribe(video_path, beam_size=5)
                    with open(out_path, "w", encoding="utf-8") as f:
                        for segment in segments:
                            f.write(segment.text.strip() + "\n")
                    self._log(f"  -> saved {os.path.relpath(out_path, folder)}")
                except Exception as exc:  # noqa: BLE001
                    self._log(f"  !! failed on {name}: {exc}")
                self.root.after(0, lambda i=i: self._update_progress(i, len(videos)))
            self._log("Done.")
        except Exception:
            self._log("Unexpected error:\n" + traceback.format_exc())
        finally:
            self.worker_running = False
            self.root.after(0, lambda: self.status_var.set("Idle"))

    def _update_progress(self, done, total):
        self.progress["value"] = done
        self.status_var.set(f"Processing {done} / {total}")


def main():
    root = TkinterDnD.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
