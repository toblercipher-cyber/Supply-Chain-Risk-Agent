import os
from elevenlabs.client import ElevenLabs

from engine.state import Agent_State

client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")  # default voice


def report_generator(state: Agent_State) -> Agent_State:
    """Generates the final text report and its ElevenLabs voice briefing.
    Appends evidence quality notice when evidence was incomplete or had errors."""

    risk = state.get("Risk_Analysis", {})
    report_text = risk.get("report", "")

    eq = risk.get("evidence_quality", {})
    if not risk.get("evidence_complete", True):
        missing = state.get("Feedback", "unspecified gaps")
        report_text += f"\n\n⚠️ EVIDENCE INCOMPLETE (max retries exhausted): {missing}"
    if eq:
        issues = []
        if eq.get("has_errors"):
            issues.append("API errors detected")
        if eq.get("has_unavailable"):
            issues.append("API unavailable for route type")
        if eq.get("has_skipped"):
            issues.append("API calls skipped (missing coordinates)")
        if eq.get("weather", "").startswith(("error", "unavailable", "skipped")):
            issues.append(f"Weather: {eq['weather']}")
        if eq.get("route", "").startswith(("error", "unavailable", "skipped")):
            issues.append(f"Route: {eq['route']}")
        if eq.get("news", "").startswith(("error", "unavailable", "skipped")):
            issues.append(f"News: {eq['news']}")
        if eq.get("internal") == "missing":
            issues.append("Internal analysis: missing")
        if issues:
            report_text += "\n\n⚠️ EVIDENCE QUALITY ISSUES: " + "; ".join(issues)

    audio_path = ""
    try:
        audio = client.text_to_speech.convert(
            voice_id=VOICE_ID,
            model_id="eleven_multilingual_v2",
            text=report_text,
        )
        audio_path = "final_report_audio.mp3"
        with open(audio_path, "wb") as f:
            for chunk in audio:
                f.write(chunk)
    except Exception as e:
        print(f"[ElevenLabs] Voice generation skipped: {e}")

    return {"Final_Report": report_text, "Audio_URL": audio_path or "not generated"}