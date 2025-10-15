from flask import Flask, request, render_template, send_file
from PIL import Image
import io
import fitz  # PyMuPDF
import cairosvg

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files["file"]
        output_format = request.form["format"].lower()

        if not file:
            return "No file uploaded", 400

        filename = file.filename.lower()

        output = io.BytesIO()

        # --- Handle SVG input ---
        if filename.endswith(".svg"):
            if output_format == "pdf":
                cairosvg.svg2pdf(file_obj=file.stream, write_to=output)
            else:
                cairosvg.svg2png(file_obj=file.stream, write_to=output)
                if output_format != "png":
                    # Convert PNG (from SVG) to requested format
                    output.seek(0)
                    img = Image.open(output)
                    final_output = io.BytesIO()
                    img.save(final_output, format=output_format.upper())
                    final_output.seek(0)
                    return send_file(final_output,
                                     as_attachment=True,
                                     download_name=f"converted.{output_format}",
                                     mimetype=f"image/{output_format}")
            output.seek(0)
            return send_file(output, as_attachment=True, download_name=f"converted.{output_format}")

        # --- Handle PDF input ---
        elif filename.endswith(".pdf"):
            doc = fitz.open(stream=file.stream.read(), filetype="pdf")
            page = doc.load_page(0)  # Convert only the first page for simplicity
            pix = page.get_pixmap()
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            img.save(output, format=output_format.upper())
            output.seek(0)
            return send_file(output, as_attachment=True, download_name=f"converted.{output_format}")

        # --- Handle regular image input ---
        else:
            img = Image.open(file.stream)
            img.save(output, format=output_format.upper())
            output.seek(0)
            return send_file(output,
                             as_attachment=True,
                             download_name=f"converted.{output_format}",
                             mimetype=f"image/{output_format}")

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
