"""
SmartMedWaste AI — Automated Test Suite for Statutory Waste System
Validates image-based visual recognition and statutory disposal-rule mapping
under Indian Biomedical Waste Management Rules, 2016 (CPCB Schedule I).

Scenarios Covered (13 Core Scenarios):
  1. Intact contaminated glass test tube
  2. Contaminated recyclable plastic test tube
  3. Urine collection bag with tubing
  4. Syringe with attached needle
  5. Used needle without syringe
  6. Broken contaminated glass vial
  7. Blood-soiled cotton or bandage
  8. Clean paper
  9. Clean cardboard
  10. Expired medicine
  11. Unknown / Non-medical object
  12. Blurry or poorly lit image
  13. Image containing multiple different waste items
"""

import os
import json
import unittest
from PIL import Image

from rules_engine import BiomedicalRulesEngine, WasteClassificationInput, DisposalDecision
from ai_model import classifier, WasteClassifier


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VALIDATION_DIR = os.path.join(BASE_DIR, "test_validation_images")
MANIFEST_PATH = os.path.join(VALIDATION_DIR, "manifest.json")


class TestStatutoryDisposalRulesEngine(unittest.TestCase):
    """Unit tests for the centralized statutory BiomedicalRulesEngine without visual dependencies."""

    def test_scenario_01_intact_glass_test_tube(self):
        item = WasteClassificationInput(
            object_class="glass_test_tube",
            material="glass",
            is_contaminated=True,
            has_metal_sharp=False
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "Blue Container")
        self.assertIn("Blue", dec.biomedical_category)
        self.assertIn("recycling", dec.authorized_treatment.lower())
        self.assertFalse(dec.requires_confirmation)

    def test_scenario_02_contaminated_plastic_test_tube(self):
        item = WasteClassificationInput(
            object_class="plastic_test_tube",
            material="plastic",
            is_contaminated=True,
            has_metal_sharp=False
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "Red Bin")
        self.assertIn("Red", dec.biomedical_category)
        self.assertIn("recycling", dec.authorized_treatment.lower())
        self.assertFalse(dec.requires_confirmation)

    def test_scenario_03_urine_collection_bag(self):
        item = WasteClassificationInput(
            object_class="urine_bag",
            material="plastic",
            is_contaminated=True,
            has_metal_sharp=False
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "Red Bin")
        self.assertIn("Red", dec.biomedical_category)
        self.assertTrue(any("sluice" in p.lower() or "drain" in p.lower() for p in dec.disposal_precautions))

    def test_scenario_04_syringe_with_attached_needle(self):
        item = WasteClassificationInput(
            object_class="syringe_with_needle",
            has_metal_sharp=True,
            is_contaminated=True
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "White Container")
        self.assertIn("White", dec.biomedical_category)
        self.assertIn("puncture-proof", dec.container_type.lower())
        self.assertIn("mutilation", dec.authorized_treatment.lower())

    def test_scenario_05_used_needle_without_syringe(self):
        item = WasteClassificationInput(
            object_class="needle_only",
            has_metal_sharp=True,
            material="metal"
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "White Container")
        self.assertIn("White", dec.biomedical_category)
        self.assertNotEqual(dec.bin_color, "Blue Bin", "Needles must go to White Container, never Blue Bin!")

    def test_scenario_06_broken_contaminated_glass_vial(self):
        item = WasteClassificationInput(
            object_class="broken_glass_vial",
            material="glass",
            is_contaminated=True,
            is_broken=True
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "Blue Container")
        self.assertIn("Blue", dec.biomedical_category)
        self.assertIn("glass", dec.material.lower())

    def test_scenario_07_blood_soiled_cotton_or_bandage(self):
        item = WasteClassificationInput(
            object_class="cotton_gauze",
            is_contaminated=True
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "Yellow Bin")
        self.assertIn("Yellow", dec.biomedical_category)
        self.assertIn("incineration", dec.authorized_treatment.lower())

    def test_scenario_08_clean_paper(self):
        item = WasteClassificationInput(
            object_class="clean_paper",
            is_contaminated=False
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "Black Bin")
        self.assertIn("Non-Biomedical", dec.biomedical_category)

    def test_scenario_09_clean_cardboard(self):
        item = WasteClassificationInput(
            object_class="clean_cardboard",
            is_contaminated=False
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "Black Bin")
        self.assertIn("Non-Biomedical", dec.biomedical_category)

    def test_scenario_10_expired_medicine(self):
        item = WasteClassificationInput(
            object_class="expired_medicine",
            is_cytotoxic=False
        )
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertEqual(dec.bin_color, "Yellow Bin")
        self.assertIn("Yellow", dec.biomedical_category)

    def test_scenario_11_unknown_or_non_medical_object(self):
        item = WasteClassificationInput(object_class="non_medical_object")
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertIn("Non-Clinical", dec.bin_color)
        self.assertIn("Not a Hospital Biomedical", dec.biomedical_category)

    def test_ambiguity_test_tube_requires_confirmation(self):
        item = WasteClassificationInput(object_class="test_tube_ambiguous")
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertTrue(dec.requires_confirmation)
        self.assertGreater(len(dec.ambiguity_questions), 0)
        self.assertEqual(dec.ambiguity_questions[0]["id"], "material")

        # Resolving as glass yields Blue
        dec_glass = BiomedicalRulesEngine.evaluate(WasteClassificationInput(object_class="test_tube_ambiguous", material="glass"))
        self.assertEqual(dec_glass.bin_color, "Blue Container")

        # Resolving as plastic yields Red
        dec_plastic = BiomedicalRulesEngine.evaluate(WasteClassificationInput(object_class="test_tube_ambiguous", material="plastic"))
        self.assertEqual(dec_plastic.bin_color, "Red Bin")

    def test_ambiguity_syringe_requires_confirmation(self):
        item = WasteClassificationInput(object_class="syringe_ambiguous")
        dec = BiomedicalRulesEngine.evaluate(item)
        self.assertTrue(dec.requires_confirmation)

        # Resolving with needle attached yields White
        dec_sharp = BiomedicalRulesEngine.evaluate(WasteClassificationInput(object_class="syringe_ambiguous", has_metal_sharp=True))
        self.assertEqual(dec_sharp.bin_color, "White Container")

        # Resolving without needle yields Red
        dec_barrel = BiomedicalRulesEngine.evaluate(WasteClassificationInput(object_class="syringe_ambiguous", has_metal_sharp=False))
        self.assertEqual(dec_barrel.bin_color, "Red Bin")


class TestVisualRecognitionAndQualityPipeline(unittest.TestCase):
    """End-to-end integration tests using authentic validation images."""

    @classmethod
    def setUpClass(cls):
        cls.classifier = classifier
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            cls.manifest = json.load(f)

    def _load_image_bytes(self, filename: str) -> bytes:
        img_path = os.path.join(VALIDATION_DIR, filename)
        self.assertTrue(os.path.exists(img_path), f"Validation image not found: {img_path}")
        with open(img_path, "rb") as f:
            return f.read()

    def test_scenario_01_visual_glass_test_tube(self):
        img_bytes = self._load_image_bytes("glass_test_tube.jpg")
        result = self.classifier.classify_image(img_bytes, filename="glass_test_tube.jpg")
        self.assertEqual(result["recommended_bin"], "Blue Container")
        self.assertIn("Blue", result["category"])
        self.assertGreaterEqual(result["confidence"], 60.0)

    def test_scenario_02_visual_plastic_test_tube(self):
        img_bytes = self._load_image_bytes("plastic_test_tube.jpg")
        result = self.classifier.classify_image(img_bytes, filename="plastic_test_tube.jpg")
        # Plastic test tube on flat surface is visually ambiguous with syringe, so it must require confirmation
        self.assertTrue(result.get("requires_confirmation"))
        self.assertGreater(len(result.get("ambiguity_questions", [])), 0)
        options = result["ambiguity_questions"][0]["options"]
        self.assertTrue(any("Red" in opt["mapped_bin"] for opt in options))

    def test_scenario_03_visual_urine_bag(self):
        img_bytes = self._load_image_bytes("urine_bag.png")
        result = self.classifier.classify_image(img_bytes, filename="urine_bag.png")
        self.assertEqual(result["recommended_bin"], "Red Bin")
        self.assertIn("Red", result["category"])
        self.assertGreaterEqual(result["confidence"], 60.0)
        self.assertFalse(result["quality_check"]["quality_defect"])

    def test_scenario_04_visual_syringe_with_needle(self):
        img_bytes = self._load_image_bytes("syringe_with_needle.jpg")
        result = self.classifier.classify_image(img_bytes, filename="syringe_with_needle.jpg")
        self.assertEqual(result["recommended_bin"], "White Container")
        self.assertIn("White", result["category"])
        self.assertGreaterEqual(result["confidence"], 50.0)

    def test_scenario_05_visual_needle_only(self):
        img_bytes = self._load_image_bytes("needle_only.jpg")
        result = self.classifier.classify_image(img_bytes, filename="needle_only.jpg")
        self.assertEqual(result["recommended_bin"], "White Container")
        self.assertIn("White", result["category"])
        self.assertGreaterEqual(result["confidence"], 75.0)

    def test_scenario_06_visual_broken_glass_vial(self):
        img_bytes = self._load_image_bytes("broken_glass_vial.jpg")
        result = self.classifier.classify_image(img_bytes, filename="broken_glass_vial.jpg")
        self.assertEqual(result["recommended_bin"], "Blue Container")
        self.assertIn("Blue", result["category"])
        self.assertGreaterEqual(result["confidence"], 80.0)

    def test_scenario_07_visual_blood_soiled_bandage(self):
        img_bytes = self._load_image_bytes("blood_bandage.jpg")
        result = self.classifier.classify_image(img_bytes, filename="blood_bandage.jpg")
        self.assertEqual(result["recommended_bin"], "Yellow Bin")
        self.assertIn("Yellow", result["category"])
        self.assertGreaterEqual(result["confidence"], 50.0)

    def test_scenario_08_visual_clean_paper(self):
        img_bytes = self._load_image_bytes("clean_paper.png")
        result = self.classifier.classify_image(img_bytes, filename="clean_paper.png")
        self.assertEqual(result["recommended_bin"], "Black Bin")
        self.assertIn("Non-Biomedical", result["category"])
        self.assertGreaterEqual(result["confidence"], 80.0)

    def test_scenario_09_visual_clean_cardboard(self):
        img_bytes = self._load_image_bytes("clean_cardboard.jpg")
        result = self.classifier.classify_image(img_bytes, filename="clean_cardboard.jpg")
        self.assertEqual(result["recommended_bin"], "Black Bin")
        self.assertIn("Non-Biomedical", result["category"])
        self.assertGreaterEqual(result["confidence"], 80.0)

    def test_scenario_10_visual_expired_medicine(self):
        img_bytes = self._load_image_bytes("expired_medicine.jpg")
        result = self.classifier.classify_image(img_bytes, filename="expired_medicine.jpg")
        self.assertEqual(result["recommended_bin"], "Yellow Bin")
        self.assertIn("Yellow", result["category"])
        self.assertGreaterEqual(result["confidence"], 80.0)

    def test_scenario_11_visual_non_medical_mouse(self):
        img_bytes = self._load_image_bytes("non_medical_mouse.jpg")
        result = self.classifier.classify_image(img_bytes, filename="non_medical_mouse.jpg")
        self.assertIn("Non-Clinical", result["recommended_bin"])
        self.assertIn("Not a Hospital Biomedical", result["category"])

    def test_scenario_12_visual_blurry_or_dark_image(self):
        img_bytes = self._load_image_bytes("blurry_dark_test.jpg")
        result = self.classifier.classify_image(img_bytes, filename="blurry_dark_test.jpg")
        self.assertFalse(result["quality_check"]["quality_pass"])
        self.assertTrue(result["human_review_required"])
        self.assertTrue(result["requires_confirmation"])
        self.assertIn("Uncertain", result["status_label"])

    def test_scenario_13_visual_multiple_waste_items(self):
        img_bytes = self._load_image_bytes("multiple_waste_items.jpg")
        result = self.classifier.classify_image(img_bytes, filename="multiple_waste_items.jpg")
        self.assertTrue(result["requires_confirmation"])
        self.assertTrue(result["human_review_required"])
        self.assertIn("Unassigned", result["recommended_bin"])
        self.assertGreater(len(result["ambiguity_questions"]), 0)


if __name__ == "__main__":
    print("=" * 70)
    print("Running SmartMedWaste AI Statutory Verification Suite (BMW Rules 2016)")
    print("=" * 70)
    suite = unittest.TestSuite()
    suite.addTest(unittest.makeSuite(TestStatutoryDisposalRulesEngine))
    suite.addTest(unittest.makeSuite(TestVisualRecognitionAndQualityPipeline))
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)
