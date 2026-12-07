import importlib.util
from pathlib import Path

import numpy as np

from feedback_intelligence.classification_model import build_model

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/calibrate_threshold.py"


def load_calibration():
    spec = importlib.util.spec_from_file_location("calibrate_threshold", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_model_tolerates_missing_accents() -> None:
    model = build_model().fit(
        [
            "El envío llegó tarde",
            "El envío nunca llegó",
            "Soporte no respondió mi correo",
            "El asesor de soporte me colgó",
        ],
        ["delivery", "delivery", "support", "support"],
    )

    assert model.predict(["envio retrasado"])[0] == "delivery"


def test_threshold_table_counts_coverage_and_precision() -> None:
    confidence = np.array([0.30, 0.55, 0.65, 0.90])
    correct = np.array([False, False, True, True])

    table = load_calibration().threshold_table(confidence, correct, (0.50, 0.60, 0.95))

    # 0.50 accepts 3 of 4 (1 wrong); 0.60 accepts 2 of 4 (both right); 0.95 accepts none.
    assert table == [(0.50, 0.75, 2 / 3), (0.60, 0.5, 1.0), (0.95, 0.0, None)]
