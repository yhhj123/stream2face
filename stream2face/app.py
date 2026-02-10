"""Gradio Web UI for stream2face."""

from __future__ import annotations

import logging
import os

import gradio as gr
import numpy as np

from stream2face.config import AppConfig, load_config
from stream2face.orchestrator import PipelineOrchestrator
from stream2face.utils.model_manager import list_rvc_models

logger = logging.getLogger(__name__)

# Global orchestrator instance
_orchestrator: PipelineOrchestrator | None = None


def _get_orchestrator() -> PipelineOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        config = load_config()
        _orchestrator = PipelineOrchestrator(config)
        _orchestrator.initialize()
    return _orchestrator


def _handle_start(
    input_type: str,
    webcam_index: int,
    rtmp_url: str,
    face_enabled: bool,
    enhance_enabled: bool,
    vcam_enabled: bool,
    rtmp_out: str,
) -> str:
    orch = _get_orchestrator()
    if orch.is_running:
        return "Already running"

    # Update config
    orch._config.input.type = input_type
    orch._config.input.webcam_index = webcam_index
    orch._config.input.rtmp_url = rtmp_url
    orch._config.face_swap.enabled = face_enabled
    orch._config.face_swap.enhancer_enabled = enhance_enabled
    orch._config.output.virtual_camera = vcam_enabled
    orch._config.output.rtmp_url = rtmp_out

    orch.start()

    if orch.error:
        return f"Error: {orch.error}"
    return "Running"


def _handle_stop() -> str:
    orch = _get_orchestrator()
    orch.stop()
    return "Stopped"


def _handle_face_upload(image_path: str | None) -> str:
    if not image_path:
        return "No image selected"
    orch = _get_orchestrator()
    success = orch.update_target_face(image_path)
    if success:
        return f"Target face loaded"
    return "No face detected in image"


def _handle_file_upload(file_path: str | None) -> str:
    if not file_path:
        return ""
    orch = _get_orchestrator()
    orch._config.input.file_path = file_path
    return file_path


def _refresh_preview() -> tuple[np.ndarray | None, str]:
    orch = _get_orchestrator()
    frame = orch.preview.get_rgb()
    fps_text = f"{orch.fps:.1f} FPS | {orch.status}"
    return frame, fps_text


def build_ui() -> gr.Blocks:
    """Build the Gradio web interface."""
    # Load config for default values
    config = load_config()

    with gr.Blocks(title="stream2face", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# stream2face")
        gr.Markdown("Real-time face swap and voice conversion for streaming")

        with gr.Row():
            # --- Left column: Controls ---
            with gr.Column(scale=1):
                gr.Markdown("### Input")
                input_type = gr.Radio(
                    ["webcam", "rtmp", "file"],
                    label="Source",
                    value=config.input.type,
                )
                webcam_index = gr.Number(label="Webcam Index", value=config.input.webcam_index, precision=0)
                rtmp_url_in = gr.Textbox(
                    label="RTMP Input URL",
                    placeholder="rtmp://...",
                    value=config.input.rtmp_url,
                    visible=config.input.type == "rtmp"
                )
                file_input = gr.File(
                    label="Video File", file_types=["video"], visible=False
                )
                file_path_state = gr.State("")

                def _toggle_inputs(choice):
                    return (
                        gr.update(visible=choice == "webcam"),
                        gr.update(visible=choice == "rtmp"),
                        gr.update(visible=choice == "file"),
                    )

                input_type.change(
                    _toggle_inputs,
                    inputs=[input_type],
                    outputs=[webcam_index, rtmp_url_in, file_input],
                )

                gr.Markdown("### Face Swap")
                face_enabled = gr.Checkbox(label="Enable", value=config.face_swap.enabled)
                target_face = gr.Image(
                    label="Target Face (upload photo)", type="filepath"
                )
                face_status = gr.Textbox(
                    label="Face Status", interactive=False, value="No face loaded"
                )
                enhance_enabled = gr.Checkbox(
                    label="Face Enhancement (GFPGAN)", value=config.face_swap.enhancer_enabled
                )

                target_face.change(
                    _handle_face_upload,
                    inputs=[target_face],
                    outputs=[face_status],
                )

                gr.Markdown("### Voice Conversion")
                voice_enabled = gr.Checkbox(label="Enable Voice Change", value=False)
                rvc_models = list_rvc_models()
                voice_model = gr.Dropdown(
                    label="Voice Model",
                    choices=rvc_models if rvc_models else ["(no models found)"],
                    interactive=bool(rvc_models),
                )
                pitch_shift = gr.Slider(
                    -12, 12, step=1, value=0, label="Pitch Shift (semitones)"
                )
                voice_status = gr.Textbox(
                    label="Voice Status", interactive=False, value="No model loaded"
                )

                def _handle_voice_model(model_name: str, pitch: int) -> str:
                    if not model_name or model_name == "(no models found)":
                        return "No model selected"
                    from stream2face.utils.model_manager import MODELS_DIR

                    model_path = str(MODELS_DIR / "rvc" / f"{model_name}.pth")
                    index_path = str(MODELS_DIR / "rvc" / f"{model_name}.index")
                    orch = _get_orchestrator()
                    orch._config.voice.f0_up_key = pitch
                    success = orch.update_voice_model(model_path, index_path)
                    if success:
                        return f"Voice model loaded: {model_name}"
                    return "Failed to load voice model"

                voice_model.change(
                    _handle_voice_model,
                    inputs=[voice_model, pitch_shift],
                    outputs=[voice_status],
                )

                gr.Markdown("### Output")
                vcam_enabled = gr.Checkbox(label="Virtual Camera (OBS)", value=config.output.virtual_camera)
                rtmp_out = gr.Textbox(
                    label="RTMP Output URL",
                    placeholder="rtmp://...",
                    value=config.output.rtmp_url
                )

                with gr.Row():
                    start_btn = gr.Button("Start", variant="primary", scale=2)
                    stop_btn = gr.Button("Stop", variant="stop", scale=1)

                status_text = gr.Textbox(
                    label="Status", interactive=False, value="Stopped"
                )

            # --- Right column: Preview ---
            with gr.Column(scale=2):
                preview_image = gr.Image(label="Live Preview", height=480)
                info_text = gr.Textbox(label="Info", interactive=False)

        # Button handlers
        start_btn.click(
            fn=_handle_start,
            inputs=[
                input_type,
                webcam_index,
                rtmp_url_in,
                face_enabled,
                enhance_enabled,
                vcam_enabled,
                rtmp_out,
            ],
            outputs=[status_text],
        )
        stop_btn.click(fn=_handle_stop, outputs=[status_text])

        # File upload handler
        file_input.upload(
            fn=_handle_file_upload,
            inputs=[file_input],
            outputs=[file_path_state],
        )

        # Periodic preview refresh
        preview_timer = gr.Timer(value=0.1)
        preview_timer.tick(
            fn=_refresh_preview,
            outputs=[preview_image, info_text],
        )

    return demo


def main():
    """Entry point for stream2face."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    logger.info("Starting stream2face...")
    demo = build_ui()
    demo.launch(server_name="0.0.0.0", server_port=7861, share=True, show_error=True)


if __name__ == "__main__":
    main()
