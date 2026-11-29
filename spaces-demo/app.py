import gradio as gr
from ethnidata import EthniData

ed = EthniData()

def analyze_name(name: str) -> tuple:
    if not name or not name.strip():
        return "—", "—", "—", "—", "—", ""

    name = name.strip()

    # Nationality
    nat = ed.predict_nationality(name)
    country = nat.get("country_name") or "Unknown"
    confidence = nat.get("confidence", 0)
    conf_str = f"{confidence:.0%}"
    top_countries = nat.get("top_countries", [])
    top_str = ""
    if top_countries:
        top_str = "\n".join(
            f"{i+1}. {c['country_name']} ({c['probability']:.0%})"
            for i, c in enumerate(top_countries[:5])
            if c.get("country_name")
        )

    # Gender
    gender_data = ed.predict_gender(name)
    gender_raw = gender_data.get("gender", "Unknown")
    gender_map = {"M": "Male", "F": "Female", "olympics": "Unknown", "phone_dir": "Unknown"}
    gender = gender_map.get(gender_raw, gender_raw)
    gender_conf = gender_data.get("confidence", 0)
    gender_str = f"{gender} ({gender_conf:.0%})"

    # Region
    region_data = ed.predict_region(name)
    region = region_data.get("region") or "Unknown"

    # Religion
    religion_data = ed.predict_religion(name)
    religion = religion_data.get("religion") if religion_data else None
    religion_str = religion or "Unknown"

    return country, conf_str, gender_str, region, religion_str, top_str


examples = [
    ["Ahmet"],
    ["Maria"],
    ["Wei"],
    ["Priya"],
    ["Giovanni"],
    ["Fatima"],
    ["James"],
    ["Yuki"],
]

with gr.Blocks(title="EthniData — Name Analysis", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        """# 🌍 EthniData — Name Analysis

Predict the **nationality, gender, region and religion** associated with any first name.
Powered by [EthniData](https://github.com/teyfikoz/ethnidata) — 5.9M+ name records, 238 countries.

> ⚠️ Predictions are statistical patterns from name databases, not personal data. Confidence reflects dataset frequency, not certainty.
"""
    )

    with gr.Row():
        name_input = gr.Textbox(
            label="Name",
            placeholder="Enter a first name (e.g. Ahmet, Maria, Wei)…",
            scale=3,
        )
        submit_btn = gr.Button("Analyze", variant="primary", scale=1)

    with gr.Row():
        country_out = gr.Textbox(label="Most likely country", interactive=False)
        conf_out = gr.Textbox(label="Confidence", interactive=False)
        gender_out = gr.Textbox(label="Gender", interactive=False)

    with gr.Row():
        region_out = gr.Textbox(label="Region", interactive=False)
        religion_out = gr.Textbox(label="Religion", interactive=False)

    top_out = gr.Textbox(label="Top country predictions", lines=5, interactive=False)

    gr.Examples(examples=examples, inputs=name_input)

    submit_btn.click(
        analyze_name,
        inputs=name_input,
        outputs=[country_out, conf_out, gender_out, region_out, religion_out, top_out],
    )
    name_input.submit(
        analyze_name,
        inputs=name_input,
        outputs=[country_out, conf_out, gender_out, region_out, religion_out, top_out],
    )

    gr.Markdown(
        """---
📦 `pip install ethnidata` · [GitHub](https://github.com/teyfikoz/ethnidata) · [Sponsor](https://github.com/sponsors/teyfikoz)
"""
    )

demo.launch()
