from math import isfinite

from flask import Flask, render_template, request

from src.pipeline.predict_pipeline import CustomData, PredictPipeline

application = Flask(__name__)
app = application

PROFILE_FIELDS = {
    "gender": ("Gender", {"female": "Female", "male": "Male"}),
    "race_ethnicity": (
        "Race or ethnicity",
        {f"group {group}": f"Group {group}" for group in "ABCDE"},
    ),
    "parental_level_of_education": (
        "Parent / guardian education",
        {
            "some high school": "Some high school",
            "high school": "High school",
            "some college": "Some college",
            "associate's degree": "Associate’s degree",
            "bachelor's degree": "Bachelor’s degree",
            "master's degree": "Master’s degree",
        },
    ),
    "lunch": ("Lunch plan", {"standard": "Standard", "free/reduced": "Free or reduced"}),
    "test_preparation_course": (
        "Test preparation",
        {"none": "Not completed", "completed": "Completed"},
    ),
}
SCORE_FIELDS = {"reading_score": "Reading score", "writing_score": "Writing score"}
EXAMPLE = {
    "gender": "female",
    "race_ethnicity": "group B",
    "parental_level_of_education": "bachelor's degree",
    "lunch": "standard",
    "test_preparation_course": "completed",
    "reading_score": "75",
    "writing_score": "78",
}


@app.route("/", methods=["GET", "POST"])
@app.route("/predictdata", methods=["GET", "POST"])
def predict_datapoint():
    values = {}
    errors = {}
    prediction = None

    if request.method == "POST":
        values = request.form
        profile = {}
        for field, (_, options) in PROFILE_FIELDS.items():
            form_field = "ethnicity" if field == "race_ethnicity" else field
            value = values.get(form_field, "")
            if value in options:
                profile[field] = value
            else:
                errors[field] = "Choose an option from the list."

        scores = {}
        for field in SCORE_FIELDS:
            try:
                score = float(values.get(field, ""))
            except ValueError:
                errors[field] = "Enter a score from 0 to 100."
                continue
            if isfinite(score) and 0 <= score <= 100:
                scores[field] = score
            else:
                errors[field] = "Enter a score from 0 to 100."

        if not errors:
            data = CustomData(**profile, **scores)
            prediction = float(PredictPipeline().predict(data.get_data_as_data_frame())[0])
    elif request.args.get("example") == "1":
        values = {**EXAMPLE, "ethnicity": EXAMPLE["race_ethnicity"]}

    return render_template(
        "home.html",
        values=values,
        errors=errors,
        prediction=prediction,
        meter_value=min(100, max(0, prediction)) if prediction is not None else None,
        profile_fields=PROFILE_FIELDS,
        score_fields=SCORE_FIELDS,
    ), 400 if errors else 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
