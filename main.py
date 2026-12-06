# CropCare AI - M1 Working Console Program
# A simple field observation log using Unit 1 Python constructs only.
# This program records observations; it does not run the trained AI model.

print("=" * 55)
print("                 CROPCARE AI")
print("          CROP HEALTH OBSERVATION CONSOLE")
print("=" * 55)

crop_types = ("Tomato", "Potato", "Bell Pepper", "Other")
symptom_options = {"spots", "yellowing", "wilting", "holes", "no visible symptoms"}
observations = []
continue_entry = "yes"

print("\nSupported crops:", ", ".join(crop_types))
print("Symptoms:", ", ".join(symptom_options))

while continue_entry == "yes":
    farmer = input("\nEnter farmer name: ").strip()
    crop = input("Enter crop name: ").strip().title()
    field_name = input("Enter field/location: ").strip()
    symptom = input("Enter main symptom: ").strip().lower()
    affected = float(input("Approximate affected plants (%): "))
    severity = input("Severity (low/medium/high): ").strip().lower()

    if symptom not in symptom_options:
        print("Symptom not in the listed options; recording it as 'other'.")
        symptom = "other"
    if affected < 0:
        affected = 0
    elif affected > 100:
        affected = 100

    if severity == "high" or affected >= 50:
        risk = "HIGH"
        advice = "Isolate affected plants and seek expert inspection soon."
    elif severity == "medium" or affected >= 20 or symptom == "spots":
        risk = "MEDIUM"
        advice = "Monitor the crop closely and inspect nearby plants."
    else:
        risk = "LOW"
        advice = "Continue routine monitoring and record any changes."

    record = {"farmer": farmer, "crop": crop, "field": field_name,
              "symptom": symptom, "affected": affected,
              "severity": severity, "risk": risk, "advice": advice}
    observations.append(record)

    print(f"\nObservation saved. Current risk level: {risk}")
    print(f"Suggested action: {advice}")
    continue_entry = input("\nAdd another observation? (yes/no): ").strip().lower()
    while continue_entry != "yes" and continue_entry != "no":
        continue_entry = input("Please enter yes or no: ").strip().lower()

print("\n" + "=" * 55)
print("              CROPCARE AI - FIELD REPORT")
print("=" * 55)
print(f"Total observations recorded: {len(observations)}")

for number, item in enumerate(observations, start=1):
    print(f"\nObservation {number}")
    print(f"Farmer: {item['farmer']} | Crop: {item['crop']}")
    print(f"Field: {item['field']} | Symptom: {item['symptom']}")
    print(f"Affected plants: {item['affected']:.1f}%")
    print(f"Severity: {item['severity']} | Risk: {item['risk']}")
    print(f"Action: {item['advice']}")

print("\nReport complete. These are rule-based guidance levels,")
print("not an AI diagnosis. Confirm disease concerns with an expert.")
