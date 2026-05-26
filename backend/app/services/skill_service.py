from pathlib import Path
from app.core.config import settings

SCIENTIFIC_ANALYSIS = "scientific"
TOOL_TRACK_ANALYSIS = "tool_track"

def _load_skill_file(filename: str) -> str:
    path = Path(settings.SKILLS_DIR) / filename
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")

def load_skill1():
    return _load_skill_file("skill1.md")

def load_skill2():
    return _load_skill_file("skill2.md")

def load_tool_track_skill():
    return _load_skill_file("skill_tool_track_sbes.md")

def normalize_analysis_type(analysis_type: str) -> str:
    if analysis_type in {SCIENTIFIC_ANALYSIS, TOOL_TRACK_ANALYSIS}:
        return analysis_type
    return SCIENTIFIC_ANALYSIS

def get_analysis_type_label(analysis_type: str) -> str:
    analysis_type = normalize_analysis_type(analysis_type)
    labels = {
        SCIENTIFIC_ANALYSIS: "Paper científico",
        TOOL_TRACK_ANALYSIS: "Paper de ferramenta / Tool Track",
    }
    return labels[analysis_type]

def load_skills_for_analysis_type(analysis_type: str):
    analysis_type = normalize_analysis_type(analysis_type)

    if analysis_type == TOOL_TRACK_ANALYSIS:
        return {
            "analysis_type": TOOL_TRACK_ANALYSIS,
            "label": get_analysis_type_label(TOOL_TRACK_ANALYSIS),
            "skills": [load_tool_track_skill()],
        }

    return {
        "analysis_type": SCIENTIFIC_ANALYSIS,
        "label": get_analysis_type_label(SCIENTIFIC_ANALYSIS),
        "skills": [load_skill1(), load_skill2()],
    }

def load_all_skills():
    return {
        "skill1": load_skill1(),
        "skill2": load_skill2(),
        "skill_tool_track_sbes": load_tool_track_skill(),
    }
