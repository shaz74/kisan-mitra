# Kisan Mitra

A web app for farmers, built with Flask. It gives a farmer three tools in one place:

1. **Crop recommendation** - the farmer enters seven soil and weather values, and a trained Random Forest model says which crop to grow.
2. **Fertilizer advice** - the farmer enters their N, P, K values and the crop, and the app says what the soil is short of or has too much of, with advice text.
3. **Plant disease detection** - the farmer uploads a photo of a leaf, and a CNN model names the disease and shows background and treatment notes.

The app works in **English, Hindi and Kannada**, and it can read live soil readings from an **ESP32 sensor** so the farmer does not have to type the values by hand.

This is a team project by **MD Shazaan Amin** and **Abhinav Kumar**. See [Attribution](#attribution) for what comes from where.

## The three features

### 1. Crop recommendation

The form on `/crop-recommend` takes nitrogen, phosphorus, potassium, temperature, humidity, pH and rainfall. `app/app.py` passes those to a scikit-learn Random Forest loaded from `app/models/RandomForest.pkl` and returns one of 22 crops (rice, maize, chickpea, mango, coffee and so on). The model was trained in the notebooks in `notebooks/` on the public Kaggle crop recommendation dataset.

### 2. Fertilizer advice

There is no machine learning here. `app/Data/fertilizer.csv` stores the ideal N, P and K values for each of the 22 crops. `app/utils/fertilizer.py` compares the farmer's numbers against those ideal values, finds the largest gap, and returns the matching advice text (N high, N low, P high, P low, K high, K low). `app/utils/fertilizer_translator.py` serves the Hindi and Kannada versions.

### 3. Plant disease detection

`app/utils/model.py` defines a ResNet9 architecture. The trained weights are in `app/models/plant_disease_model.pth` and cover 38 leaf classes from the PlantVillage dataset (14 crops, each with its diseases plus a healthy class). Before predicting, `is_leaf_image()` uses OpenCV to check that the uploaded photo actually contains green leaf pixels, so a photo of something else is rejected instead of being force-fitted to a disease.

Disease names and descriptions are translated in `app/utils/disease_translations/`. The Hindi file covers all 38 classes; the Kannada file currently covers 28 of them.

## Languages

The interface strings live in `app/static/translations/en.json`, `hi.json` and `kn.json`. A language switch sets `/set-language/<lang>`, and a context processor injects the right strings into every template.

## ESP32 soil sensor

An ESP32 board with a soil sensor sits in the field and serves its latest readings as JSON on its own local IP. The browser cannot call the device directly (CORS, and the device is on the field network), so Flask proxies it:

- The ESP32 address is `ESP_URL` near the top of `app/app.py` (`http://<device-ip>/readings`). Change it to match your device.
- `GET /api/sensor-data` on the Flask side fetches that JSON and returns it to the page.
- On the crop page the browser polls the proxy, fills the seven fields, and submits the form automatically. If the sensor is offline, the farmer can still type the values.

The ESP32 build notes, wiring and troubleshooting write-ups are the `ESP32_*.md` files in the repository root, starting with `ESP32_START_HERE.md`.

## Tech stack

| Part | Used for |
| --- | --- |
| Flask 1.1.2 + Jinja2 | web app, routes, templates |
| Bootstrap 3 (vendored) | page styling |
| scikit-learn | Random Forest crop model (pickle) |
| PyTorch 1.7 (CPU) + torchvision | ResNet9 disease model |
| pandas, NumPy | reading the fertilizer CSV, input handling |
| OpenCV (`cv2`) | green-leaf check before prediction |
| Pillow | image decoding |
| requests | talking to the ESP32 |

## Run it locally

```bash
cd app
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000>.

Two things to know:

- **Start from inside `app/`.** Every path in the code is relative (`models/RandomForest.pkl`, `Data/fertilizer.csv`, `models/plant_disease_model.pth`), so running `python app.py` from the repository root will fail to find the models.
- **Python version.** `app/Runtime.txt` pins 3.6.12 for Heroku-style deploys, and the code also runs on 3.9. The PyTorch CPU wheels in `app/requirements.txt` are pinned for those versions.

Optional: the app reads `OPENWEATHER_API_KEY` from the environment (`app/config.py`). No current route calls it; set it only if you add a weather lookup.

For deployment, `app/Procfile` runs `gunicorn app:app`.

## Repository layout

```
app/                  the Flask application
  app.py              routes: crop, fertilizer, disease, sensor proxy, language switch
  config.py           environment settings
  models/             RandomForest.pkl, plant_disease_model.pth (loaded at startup)
  Data/fertilizer.csv ideal N, P, K values per crop
  utils/              model architecture, fertilizer logic, disease dictionary, translators
  templates/          Jinja2 pages
  static/             CSS, images, JS, translation JSON
Data-processed/       cleaned datasets used by the notebooks
Data-raw/             raw source datasets
models/               extra classifier artifacts from the training notebooks
notebooks/            training notebooks for the crop model and the disease model
```

## Data

- Crop recommendation dataset: <https://www.kaggle.com/atharvaingle/crop-recommendation-dataset>
- Fertilizer dataset: the custom-built CSV in `Data-processed/fertilizer.csv`, taken from Harvestify
- Plant disease dataset: <https://www.kaggle.com/vipoooool/new-plant-diseases-dataset>

## Attribution

This is a team project by **MD Shazaan Amin** ([@shaz74](https://github.com/shaz74)) and **Abhinav Kumar** ([@Abhi96083](https://github.com/Abhi96083)). The first public copy of the code is at <https://github.com/Abhi96083/KisanMitra>.

It builds on the open-source **Harvestify** project by Gladiator07 (<https://github.com/Gladiator07/Harvestify>). The base Flask application, the three features (crop recommendation, fertilizer advice, plant disease detection), the datasets and the disease-training notebook come from Harvestify. The **Hindi and Kannada translation layer** and the **ESP32 soil-sensor integration** were added on top of that base by this team.

The original Harvestify README is kept in this repository as `README_upstream_harvestify.md`.

## Licence

GNU General Public License v3.0, the same licence as Harvestify, because this work is derived from it. See [LICENSE](LICENSE).
