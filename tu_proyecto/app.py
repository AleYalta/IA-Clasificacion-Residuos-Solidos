from flask import Flask, request, jsonify, render_template
import os
from werkzeug.utils import secure_filename
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, decode_predictions, preprocess_input
from tensorflow.keras.preprocessing import image
import numpy as np

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

model = MobileNetV2(weights='imagenet')

# Listas de etiquetas válidas (basadas en etiquetas ImageNet)
organicos = {
    'pineapple', 'banana', 'apple', 'orange', 'lemon', 'carrot', 'broccoli', 'cucumber',
    'strawberry', 'watermelon', 'grape', 'tomato', 'potato', 'onion', 'pear', 'peach',
    'mango', 'cherry', 'avocado', 'lettuce', 'garlic', 'sweet_potato', 'bread',
    'egg', 'carton', 'paper', 'cigarette_pack', 'cigar', 'styrofoam', 'envelope',
    'French_loaf', 'pomegranate', 'binder'
}

inorganicos = {
    'can', 'plastic_bag', 'glass_bottle', 'plastic_bottle', 'book',
    'eraser', 'clipboard', 'file', 'pencil', 'watch', 'screw', 'clothes',
    'electrical_cables', 'bottlecap', 'water_bottle', 'diaper',
    'shampoo_bottle', 'wine_bottle'
}


@app.route('/')
def index():
    return render_template('inicio.html')


@app.route('/predict', methods=['POST'])
def predict():
    try:
        file = request.files['file']
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        img = image.load_img(filepath, target_size=(224, 224))
        x = image.img_to_array(img)
        x = np.expand_dims(x, axis=0)
        x = preprocess_input(x)

        preds = model.predict(x)
        decoded = decode_predictions(preds, top=3)[0]

        # Tomamos la mejor predicción
        predicted_label = decoded[0][1]  # nombre del objeto
        prob = float(decoded[0][2])

        # Clasificación según lista
        if predicted_label in organicos:
            categoria = "Orgánico"
            etiqueta = predicted_label
        elif predicted_label in inorganicos:
            categoria = "Inorgánico"
            etiqueta = predicted_label
        else:
            categoria = "No reconocido"
            etiqueta = "No reconocido"
            prob = 1.0  # o deja 1 - prob si prefieres penalizar

        probabilidades = {
            "organico": prob if categoria == "Orgánico" else 0.0,
            "inorganico": prob if categoria == "Inorgánico" else 0.0,
            "no_reconocido": prob if categoria == "No reconocido" else 0.0
        }

        diferencias = {
            "T_organico_inorganico": abs(probabilidades["organico"] - probabilidades["inorganico"]),
            "P_organico_inorganico": 0.01,
            "T_organico_no_reconocido": abs(probabilidades["organico"] - probabilidades["no_reconocido"]),
            "P_organico_no_reconocido": 0.01,
            "T_inorganico_no_reconocido": abs(probabilidades["inorganico"] - probabilidades["no_reconocido"]),
            "P_inorganico_no_reconocido": 0.01,
        }

        return jsonify({
            "producto": etiqueta,
            "prediccion": categoria,
            "probabilidades": probabilidades,
            **diferencias
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
