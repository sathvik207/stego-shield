from flask import Flask, render_template, request, send_file
from PIL import Image

app = Flask(__name__)


def encode_message(img, message):
    message += "###END###"
    binary = "".join(format(ord(i), "08b") for i in message)

    data = img.getdata()
    new_data = []
    index = 0

    for pixel in data:
        r, g, b = pixel[:3]

        if index < len(binary):
            r = (r & ~1) | int(binary[index])
            index += 1
        if index < len(binary):
            g = (g & ~1) | int(binary[index])
            index += 1
        if index < len(binary):
            b = (b & ~1) | int(binary[index])
            index += 1

        new_data.append((r, g, b))

    img.putdata(new_data)
    return img


def decode_message(img):
    data = img.getdata()
    binary = ""

    for pixel in data:
        r, g, b = pixel[:3]
        binary += str(r & 1)
        binary += str(g & 1)
        binary += str(b & 1)

    chars = [binary[i : i + 8] for i in range(0, len(binary), 8)]
    message = ""

    for ch in chars:
        if len(ch) == 8:
            message += chr(int(ch, 2))
            if "###END###" in message:
                break

    return message.replace("###END###", "")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/encode", methods=["GET", "POST"])
def encode():
    if request.method == "POST":
        file = request.files["image"]
        message = request.form["message"]
        password = request.form["password"]

        full_message = password + "::" + message

        img = Image.open(file).convert("RGB")
        img = encode_message(img, full_message)
        img.save("encoded.png")

        return send_file("encoded.png", as_attachment=True)

    return render_template("encode.html")


@app.route("/decode", methods=["GET", "POST"])
def decode():
    if request.method == "POST":
        file = request.files["image"]
        entered_password = request.form["password"]

        img = Image.open(file).convert("RGB")
        result = decode_message(img)

        if "::" in result:
            saved_password, hidden_message = result.split("::", 1)
        else:
            return "No password data found. Use newly encoded image."

        if entered_password == saved_password:
            return f"Hidden Message: {hidden_message}"
        else:
            return "Wrong Password"

    return render_template("decode.html")


if __name__ == "__main__":
    app.run(debug=True)
