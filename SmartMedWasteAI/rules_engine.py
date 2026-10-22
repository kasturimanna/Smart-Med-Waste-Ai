"""
Biomedical Waste Rules Engine based on Indian Biomedical Waste Management Rules, 2016
(incorporating amendments and CPCB guidelines).

Separates pure object recognition from statutory waste-disposal categorization.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class WasteClassificationInput:
    object_class: str                       # e.g., 'syringe_with_needle', 'urine_bag', 'glass_test_tube', etc.
    material: Optional[str] = None          # 'metal', 'plastic', 'glass', 'cotton_textile', 'paper', 'chemical', 'unknown'
    is_contaminated: Optional[bool] = None  # None = unknown, True = contaminated, False = clean
    has_metal_sharp: Optional[bool] = None  # None = unknown, True = has sharp needle/blade
    is_broken: Optional[bool] = None        # True = broken glass, False = intact
    is_cytotoxic: Optional[bool] = None     # True = cytotoxic/cancer drug, False = standard pharma
    is_liquid_drained: Optional[bool] = None # For urine bags/fluid containers


@dataclass
class DisposalDecision:
    object_detected: str
    material: str
    biomedical_category: str
    bin_color: str
    container_type: str
    authorized_treatment: str
    disposal_precautions: List[str]
    regulatory_reference: str
    requires_confirmation: bool = False
    ambiguity_questions: List[Dict[str, Any]] = field(default_factory=list)
    status_label: str = "Verified Recommendation"


class BiomedicalRulesEngine:
    """
    Centralized, validated rules engine strictly implementing Schedule I of 
    Biomedical Waste Management Rules, 2016 (Ministry of Environment, Forest & Climate Change).
    """

    @classmethod
    def evaluate(cls, item: WasteClassificationInput) -> DisposalDecision:
        obj = item.object_class.lower()

        # ----------------------------------------------------------------------
        # 1. SHARPS: Needles, Scalpels, Syringes with Fixed Needles (WHITE CONTAINER)
        # ----------------------------------------------------------------------
        # Under CPCB 2016 Rules: Waste sharps including metals must go into
        # White Translucent, Puncture-Proof, Tamper-Proof Containers (NOT Blue Bin!).
        if obj in ["syringe_with_needle", "needle_only", "scalpel_blade"]:
            return DisposalDecision(
                object_detected="Syringe with Needle" if "syringe" in obj else "Needle / Sharp",
                material="Metal and Plastic composite" if "syringe" in obj else "Stainless Steel / Metal",
                biomedical_category="White (Translucent) - Waste Sharps",
                bin_color="White Container",
                container_type="Puncture-proof, leak-proof, tamper-proof translucent container",
                authorized_treatment="Autoclaving or Dry Heat Sterilization followed by shredding/mutilation or encapsulation in metal recovery pit",
                disposal_precautions=[
                    "CRITICAL: Never recap, bend, or break needles by hand.",
                    "Deposit directly into the designated puncture-proof White container.",
                    "If using a needle-cutter/burner, cut needle at the hub immediately after use."
                ],
                regulatory_reference="Schedule I, Category (White), Biomedical Waste Management Rules, 2016",
                requires_confirmation=False,
                status_label="Verified Statutory Stream"
            )

        # ----------------------------------------------------------------------
        # 2. PLASTIC SYRINGE (WITHOUT NEEDLE) -> RED BIN
        # ----------------------------------------------------------------------
        # Contaminated plastic syringes without needles go into RED bin.
        if obj == "syringe_without_needle":
            return DisposalDecision(
                object_detected="Syringe Barrel",
                material="Recyclable Medical Polymer (Polypropylene)",
                biomedical_category="Red - Contaminated Recyclable Waste",
                bin_color="Red Bin",
                container_type="Non-chlorinated plastic red bag or rigid container",
                authorized_treatment="Autoclaving / Microwaving / Hydroclaving followed by shredding or mutilation, and sent to registered plastic recyclers",
                disposal_precautions=[
                    "Ensure the needle has been removed and safely disposed of in the White sharp container.",
                    "Place plastic barrel directly in the Red container.",
                    "Never incinerate chlorinated plastics."
                ],
                regulatory_reference="Schedule I, Category (Red), Biomedical Waste Management Rules, 2016",
                requires_confirmation=False,
                status_label="Verified Statutory Stream"
            )

        # ----------------------------------------------------------------------
        # 3. CONTAMINATED RECYCLABLE PLASTICS (RED BIN)
        # ----------------------------------------------------------------------
        # Urine collection bags, IV bottles, tubing sets, catheters, vacutainers, gloves, protective glasses
        if obj in ["urine_bag", "iv_bottle_tubing", "plastic_catheter", "plastic_test_tube", "contaminated_gloves", "medical_glasses"] or "glove" in obj:
            precautions = [
                "Empty all liquid/drainage contents into hospital sluice/sanitary sewerage before disposal.",
                "Discard the plastic bag, tubing, or bottle into the non-chlorinated Red container.",
                "Material will be disinfected and sent for registered recycling."
            ]
            if obj == "urine_bag":
                precautions.insert(0, "MANDATORY: Drain urine completely into the sluice sink before disposal.")
            
            obj_name_map = {
                "urine_bag": "Urine Bag",
                "iv_bottle_tubing": "IV Bottle / Tubing",
                "plastic_catheter": "Catheter",
                "plastic_test_tube": "Plastic Test Tube",
                "contaminated_gloves": "Medical Gloves",
                "medical_glasses": "Safety Glasses"
            }

            return DisposalDecision(
                object_detected=obj_name_map.get(obj, "Medical Gloves" if "glove" in obj else "Medical Plastic"),
                material="Medical Grade Plastic / Latex / Polymer",
                biomedical_category="Red - Contaminated Recyclable Waste",
                bin_color="Red Bin",
                container_type="Non-chlorinated plastic red bag or autoclavable container",
                authorized_treatment="Autoclaving / Microwaving / Hydroclaving followed by shredding and registered polymer recycling",
                disposal_precautions=precautions,
                regulatory_reference="Schedule I, Category (Red), Biomedical Waste Management Rules, 2016",
                requires_confirmation=False,
                status_label="Verified Statutory Stream"
            )

        # ----------------------------------------------------------------------
        # 4. GLASSWARE & BROKEN GLASS (BLUE CONTAINER)
        # ----------------------------------------------------------------------
        # Contaminated glass test tubes, glass ampoules, medicine vials
        # CPCB Rule: Blue Container with blue marking is specifically for glassware & body implants!
        if obj in ["glass_test_tube", "broken_glass_vial", "glass_ampoule", "glassware"]:
            # Check for cytotoxic drug exception
            if item.is_cytotoxic:
                return DisposalDecision(
                    object_detected="Cytotoxic Glass Vial",
                    material="Borosilicate Glass contaminated with Cytotoxic Drug",
                    biomedical_category="Yellow - Cytotoxic Pharmaceutical Waste",
                    bin_color="Yellow Bin",
                    container_type="Yellow bag/container with prominent 'CYTOTOXIC' biohazard symbol",
                    authorized_treatment="Incineration at > 1200 °C in secondary chamber or encapsulation",
                    disposal_precautions=[
                        "Toxic antineoplastic/chemotherapy residues present.",
                        "Must be packaged in yellow bags bearing the Cytotoxic hazard symbol.",
                        "Must NOT be recycled with standard glassware."
                    ],
                    regulatory_reference="Schedule I, Category (Yellow)(g), Biomedical Waste Management Rules, 2016",
                    requires_confirmation=False,
                    status_label="Specialized Cytotoxic Stream"
                )

            return DisposalDecision(
                object_detected="Broken Glass Vial" if obj == "broken_glass_vial" else "Glass Test Tube",
                material="Borosilicate Glass",
                biomedical_category="Blue - Glassware & Metallic Implants",
                bin_color="Blue Container",
                container_type="Puncture-proof and leak-proof box or container with Blue marking",
                authorized_treatment="Disinfection (soaking in 1-2% Sodium Hypochlorite) or autoclaving/microwaving, then sent for glass recycling",
                disposal_precautions=[
                    "Handle broken glass with protective forceps or puncture-resistant gloves; never with bare hands.",
                    "Deposit in the Blue puncture-proof container (do NOT place broken glass in regular plastic bags).",
                    "Do NOT mix with metal needles (needles belong in White container)."
                ],
                regulatory_reference="Schedule I, Category (Blue), Biomedical Waste Management Rules, 2016",
                requires_confirmation=False,
                status_label="Verified Statutory Stream"
            )

        # ----------------------------------------------------------------------
        # 5. SOILED / INFECTIOUS COTTON, GAUZE, PPE & BANDAGES (YELLOW BIN)
        # ----------------------------------------------------------------------
        # Human anatomical waste, soiled waste contaminated with blood, body fluids, soiled caps/shoe covers
        if obj in ["cotton_gauze", "blood_bandage", "soiled_swab", "medical_cap", "shoe_cover"] or "shoe_cover" in obj:
            obj_disp = "Gauze"
            if "cap" in obj:
                obj_disp = "Medical Cap"
            elif "shoe" in obj:
                obj_disp = "Shoe Cover"
            elif "bandage" in obj:
                obj_disp = "Bandage"

            return DisposalDecision(
                object_detected=obj_disp,
                material="Cellulose / Cotton / Non-Woven Polypropylene",
                biomedical_category="Yellow - Soiled & Infectious Waste",
                bin_color="Yellow Bin",
                container_type="Non-chlorinated yellow plastic bag",
                authorized_treatment="Incineration in high-temperature dual-chamber incinerator or Plasma Pyrolysis",
                disposal_precautions=[
                    "Tie yellow bag securely when 2/3 full using barcoded tamper-evident tags.",
                    "Do NOT mix with plastic IV bottles or metal sharps.",
                    "Must be sent to authorized Common Bio-medical Waste Treatment Facility (CBWTF) within 48 hours."
                ],
                regulatory_reference="Schedule I, Category (Yellow)(b), Biomedical Waste Management Rules, 2016",
                requires_confirmation=False,
                status_label="Verified Statutory Stream"
            )

        # ----------------------------------------------------------------------
        # 6. PHARMACEUTICAL & EXPIRED DRUGS (YELLOW BIN / SPECIALIZED)
        # ----------------------------------------------------------------------
        if obj in ["expired_medicine", "pharmaceutical_pills"]:
            is_cyto = item.is_cytotoxic is True
            return DisposalDecision(
                object_detected="Medicine / Pharma",
                material="Pharmaceutical formulations & packaging",
                biomedical_category="Yellow - Cytotoxic Drug" if is_cyto else "Yellow - Expired Pharmaceutical Waste",
                bin_color="Yellow Bin",
                container_type="Yellow non-chlorinated plastic container" + (" marked CYTOTOXIC" if is_cyto else ""),
                authorized_treatment="Incineration at > 1200 °C for cytotoxic, or encapsulation and hazardous waste landfill disposal",
                disposal_precautions=[
                    "Never discard expired medicines in patient sinks, municipal drains, or general trash.",
                    "Keep cytotoxic chemotherapy drugs strictly segregated in bags with cytotoxic labeling.",
                    "Maintain accurate drug destruction inventory log."
                ],
                regulatory_reference="Schedule I, Category (Yellow)(c & d), Biomedical Waste Management Rules, 2016",
                requires_confirmation=False,
                status_label="Verified Statutory Stream"
            )

        # ----------------------------------------------------------------------
        # 7. CLEAN GENERAL WASTE (BLACK / GREEN MUNICIPAL BIN)
        # ----------------------------------------------------------------------
        # Clean office paper, dry cardboard packaging, uncontaminated wrappers
        if obj in ["clean_paper", "clean_cardboard", "general_trash"]:
            # If confirmed contaminated, escalates to Yellow
            if item.is_contaminated:
                return DisposalDecision(
                    object_detected="Contaminated Paper",
                    material="Cellulose / Fiber (Bio-contaminated)",
                    biomedical_category="Yellow - Soiled Waste",
                    bin_color="Yellow Bin",
                    container_type="Non-chlorinated yellow plastic bag",
                    authorized_treatment="Incineration in dual-chamber incinerator",
                    disposal_precautions=[
                        "Clean paper contaminated with blood/fluids MUST be treated as infectious soiled waste.",
                        "Place in Yellow biohazard bag."
                    ],
                    regulatory_reference="Schedule I, Category (Yellow)(b), Biomedical Waste Management Rules, 2016",
                    requires_confirmation=False,
                    status_label="Contamination Escalation Stream"
                )

            return DisposalDecision(
                object_detected="Paper" if "paper" in obj else "Cardboard",
                material="Cellulose Paper / Cardboard (Non-Hazardous)",
                biomedical_category="Non-Biomedical General Municipal Waste",
                bin_color="Black Bin",
                container_type="Black / Green municipal refuse dustbin",
                authorized_treatment="Municipal Solid Waste recycling or sanitary composting",
                disposal_precautions=[
                    "Ensure paper has not come into contact with blood, secretions, or chemical spills.",
                    "Keep segregated from hospital clinical waste streams to prevent unnecessary incineration costs."
                ],
                regulatory_reference="Rule 3 & Schedule I (Exclusions), Biomedical Waste Management Rules, 2016",
                requires_confirmation=False,
                status_label="Verified Non-Biomedical Waste"
            )

        # ----------------------------------------------------------------------
        # 8. AMBIGUOUS OBJECT: TEST TUBE (GLASS vs PLASTIC)
        # ----------------------------------------------------------------------
        if obj == "test_tube_ambiguous":
            # If user already resolved material:
            if item.material == "glass":
                return cls.evaluate(WasteClassificationInput(object_class="glass_test_tube", material="glass"))
            elif item.material == "plastic":
                return cls.evaluate(WasteClassificationInput(object_class="plastic_test_tube", material="plastic"))
            
            # Unresolved material -> trigger ambiguity questions
            return DisposalDecision(
                object_detected="Test Tube",
                material="Undetermined (Glass or Plastic)",
                biomedical_category="Classification Requires Material Confirmation",
                bin_color="Unassigned (Blue or Red)",
                container_type="Pending Material Confirmation",
                authorized_treatment="Pending Material Confirmation",
                disposal_precautions=[
                    "Glass test tubes must be placed in BLUE puncture-proof container.",
                    "Plastic vacutainers / test tubes must be placed in RED container.",
                    "Please answer the material confirmation prompt below."
                ],
                regulatory_reference="Biomedical Waste Management Rules 2016 (Schedule I: Red vs Blue comparison)",
                requires_confirmation=True,
                ambiguity_questions=[
                    {
                        "id": "material",
                        "question": "What material is this test tube made of?",
                        "options": [
                            {"value": "glass", "label": "Glass (Blue Container for Glassware)", "mapped_bin": "Blue Container"},
                            {"value": "plastic", "label": "Plastic / Vacutainer (Red Bin for Recyclable Plastics)", "mapped_bin": "Red Bin"}
                        ]
                    }
                ],
                status_label="Classification Requires Confirmation"
            )

        # ----------------------------------------------------------------------
        # 9. AMBIGUOUS OBJECT: GENERAL SYRINGE (WITH OR WITHOUT NEEDLE)
        # ----------------------------------------------------------------------
        if obj == "syringe_ambiguous":
            if item.has_metal_sharp is True:
                return cls.evaluate(WasteClassificationInput(object_class="syringe_with_needle", has_metal_sharp=True))
            elif item.has_metal_sharp is False:
                return cls.evaluate(WasteClassificationInput(object_class="syringe_without_needle", has_metal_sharp=False))

            return DisposalDecision(
                object_detected="Syringe",
                material="Plastic / Metal Composite",
                biomedical_category="Classification Requires Sharp Confirmation",
                bin_color="Unassigned (White or Red)",
                container_type="Pending Needle Status",
                authorized_treatment="Pending Needle Status",
                disposal_precautions=[
                    "If metal needle is attached, statutory destination is WHITE puncture-proof container.",
                    "If needle is severed or absent, plastic barrel belongs in RED container.",
                    "Please confirm needle attachment below."
                ],
                regulatory_reference="Biomedical Waste Management Rules 2016 (Schedule I: White vs Red comparison)",
                requires_confirmation=True,
                ambiguity_questions=[
                    {
                        "id": "has_metal_sharp",
                        "question": "Does this syringe still have the metal needle attached?",
                        "options": [
                            {"value": "yes", "label": "Yes, needle attached (White Puncture-Proof Container)", "mapped_bin": "White Container"},
                            {"value": "no", "label": "No, needle detached / barrel only (Red Recyclable Bin)", "mapped_bin": "Red Bin"}
                        ]
                    }
                ],
                status_label="Classification Requires Confirmation"
            )

        # ----------------------------------------------------------------------
        # 10. NON-MEDICAL OBJECT / UNRELATED ITEM
        # ----------------------------------------------------------------------
        if obj in ["non_medical_object", "electronics", "mouse", "household"]:
            return DisposalDecision(
                object_detected="Non-Medical Object",
                material="Non-Clinical Everyday Object",
                biomedical_category="Not a Hospital Biomedical Waste Stream",
                bin_color="Non-Clinical (Do not dispose in Biohazard bins)",
                container_type="E-Waste / Domestic Facility",
                authorized_treatment="Separate electronic / domestic disposal protocol",
                disposal_precautions=[
                    "This item is NOT clinical hospital waste.",
                    "Do NOT place electronic devices or household objects into hospital biohazard bins.",
                    "Send to hospital IT / electronics reclamation department."
                ],
                regulatory_reference="E-Waste (Management) Rules / Solid Waste Management Rules",
                requires_confirmation=False,
                status_label="Non-Medical Object Detected"
            )

        # ----------------------------------------------------------------------
        # 11. UNKNOWN OR UNIDENTIFIED OBJECT
        # ----------------------------------------------------------------------
        return DisposalDecision(
            object_detected="Unidentified Item",
            material="Undetermined",
            biomedical_category="Uncertain — Manual Verification Required",
            bin_color="Unassigned — Consult Infection Control Officer",
            container_type="Quarantine inspection container",
            authorized_treatment="Manual review by Hospital Infection Control Committee (HICC)",
            disposal_precautions=[
                "Model confidence is insufficient to safely determine statutory biomedical category.",
                "Do NOT default to arbitrary bins. Wear puncture-resistant gloves and inspect manually.",
                "Select the appropriate verified stream from the dropdown before logging."
            ],
            regulatory_reference="Hospital Infection Control Manual & CPCB Precautionary Principle",
            requires_confirmation=True,
            ambiguity_questions=[
                {
                    "id": "manual_stream",
                    "question": "Select the verified clinical waste stream for this item:",
                    "options": [
                        {"value": "White Container", "label": "White (Needles & Metal Sharps)", "mapped_bin": "White Container"},
                        {"value": "Yellow Bin", "label": "Yellow (Soiled Cotton, Bandages, Anatomical Waste)", "mapped_bin": "Yellow Bin"},
                        {"value": "Red Bin", "label": "Red (Plastic IV Bottles, Catheters, Tubing, Urine Bags)", "mapped_bin": "Red Bin"},
                        {"value": "Blue Container", "label": "Blue (Glassware, Glass Ampoules, Vials)", "mapped_bin": "Blue Container"},
                        {"value": "Black Bin", "label": "Black (Clean Paper, Packaging, Food Refuse)", "mapped_bin": "Black Bin"}
                    ]
                }
            ],
            status_label="Uncertain — Manual Verification Required"
        )
