document.addEventListener('DOMContentLoaded', () => {
  const form = document.querySelector('#formulario');
  const fileInput = document.querySelector('#file');
  const imgPreview = document.querySelector('#imagenSubida');

  form.onsubmit = async (e) => {
    e.preventDefault();

    if (fileInput.files.length === 0) {
      alert("Por favor selecciona un archivo.");
      return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    // Mostrar vista previa local de la imagen
    const reader = new FileReader();
    reader.onload = () => {
      imgPreview.src = reader.result;
      imgPreview.style.display = 'block';
    };
    reader.readAsDataURL(fileInput.files[0]);

    try {
      const res = await fetch("/predict", {
        method: "POST",
        body: formData
      });

      if (!res.ok) {
        const errorData = await res.json();
        console.error("Error del servidor:", errorData.error || "Sin mensaje.");
        alert("Ocurrió un error al hacer la predicción.");
        return;
      }

      const data = await res.json();
      console.log("Datos recibidos del backend:", data);

      // Verifica existencia de campos antes de asignar
      if (data.producto !== undefined) document.querySelector("#producto").value = data.producto;
      if (data.prediccion !== undefined) document.querySelector("#prediccion").value = data.prediccion;

      if (data.probabilidades) {
        document.querySelector("#organico").value = (data.probabilidades.organico * 100).toFixed(1) + "%";
        document.querySelector("#inorganico").value = (data.probabilidades.inorganico * 100).toFixed(1) + "%";
        document.querySelector("#no_reconocido").value = (data.probabilidades.no_reconocido * 100).toFixed(1) + "%";
      }

      if (data.T_organico_inorganico !== undefined) {
        document.querySelector("#T_organico_inorganico").value = data.T_organico_inorganico;
        document.querySelector("#P_organico_inorganico").value = data.P_organico_inorganico;
        document.querySelector("#T_organico_no_reconocido").value = data.T_organico_no_reconocido;
        document.querySelector("#P_organico_no_reconocido").value = data.P_organico_no_reconocido;
        document.querySelector("#T_inorganico_no_reconocido").value = data.T_inorganico_no_reconocido;
        document.querySelector("#P_inorganico_no_reconocido").value = data.P_inorganico_no_reconocido;
      }

    } catch (err) {
      console.error("Error al conectar con el backend:", err);
      alert("Ocurrió un error al hacer la predicción.");
    }
  };
});