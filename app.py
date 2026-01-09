from flask import Flask, render_template, request

app = Flask(__name__)

def validate_positive(name: str, x) -> float:
    if x is None or str(x).strip() == "":
        raise ValueError(f"{name} tidak boleh kosong.")
    try:
        x = float(x)
    except Exception:
        raise ValueError(f"{name} harus berupa angka.")
    if x <= 0:
        raise ValueError(f"{name} harus > 0.")
    return x

def mm2_manual_metrics(interarrival_min: float, service_min: float) -> dict:
    interarrival_min = validate_positive("Waktu antar kedatangan (menit)", interarrival_min)
    service_min = validate_positive("Waktu pelayanan per pelayan (menit)", service_min)

    lam = 1.0 / interarrival_min
    mu = 1.0 / service_min
    rho = lam / (2.0 * mu)

    denom = (mu - lam / 2.0)
    if denom <= 0:
        raise ValueError("Sistem tidak stabil (μ - λ/2 <= 0). Pastikan ρ < 1.")

    W = 1.0 / denom
    Wq = (lam ** 2) / (2.0 * mu * denom)

    return {
        "lambda_rate_per_min": lam,
        "mu_rate_per_min": mu,
        "rho": rho,
        "W_min": W,
        "Wq_min": Wq,
        "denom": denom,
    }

def build_steps_math(interarrival_min: float, service_min: float, manual: dict):
    lam = manual["lambda_rate_per_min"]
    mu = manual["mu_rate_per_min"]
    rho = manual["rho"]
    W = manual["W_min"]
    Wq = manual["Wq_min"]
    denom = manual["denom"]

    return [
        {"title": "Queueing Model", "latex": r"\text{Model: } M/M/2 \ \ (s=2)"},
        {"title": "Diketahui", "latex": rf"A={interarrival_min:.6g}\ \text{{ menit}},\ S={service_min:.6g}\ \text{{ menit}}"},
        {"title": "1) Laju Kedatangan (\\(\\lambda\\))",
         "latex": rf"\lambda=\frac{{1}}{{A}}=\frac{{1}}{{{interarrival_min:.6g}}}={lam:.6g}\ \text{{pelanggan/menit}}"},
        {"title": "2) Laju Pelayanan (\\(\\mu\\))",
         "latex": rf"\mu=\frac{{1}}{{S}}=\frac{{1}}{{{service_min:.6g}}}={mu:.6g}\ \text{{pelanggan/menit}}"},
        {"title": "3) Pemanfaatan (\\(\\rho\\))",
         "latex": rf"\rho=\frac{{\lambda}}{{2\mu}}=\frac{{{lam:.6g}}}{{2({mu:.6g})}}={rho:.6g}"},
        {"title": "4) Hitung (\\(\\mu-\\lambda/2\\))",
         "latex": rf"\mu-\lambda/2=({mu:.6g})-\frac{{{lam:.6g}}}{{2}}={denom:.6g}"},
        {"title": "5) Waktu dalam Sistem (\\(W\\))",
         "latex": rf"W=\frac{{1}}{{\mu-\lambda/2}}=\frac{{1}}{{{denom:.6g}}}={W:.6g}\ \text{{menit}}"},
        {"title": "6) Waktu Tunggu Antrian (\\(W_q\\))",
         "latex": rf"W_q=\frac{{\lambda^2}}{{2\mu(\mu-\lambda/2)}}=\frac{{({lam:.6g})^2}}{{2({mu:.6g})({denom:.6g})}}={Wq:.6g}\ \text{{menit}}"},
    ]

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/calculate", methods=["POST"])
def calculate():
    try:
        interarrival = request.form.get("interarrival")
        service = request.form.get("service")

        interarrival_val = validate_positive("Waktu antar kedatangan (menit)", interarrival)
        service_val = validate_positive("Waktu pelayanan per pelayan (menit)", service)

        manual = mm2_manual_metrics(interarrival_val, service_val)
        steps_math = build_steps_math(interarrival_val, service_val, manual)

        explanation = [
            "λ (lambda): rata-rata pelanggan datang per menit.",
            "μ (mu): rata-rata pelanggan dilayani per menit oleh 1 pelayan.",
            "ρ (rho): tingkat pemanfaatan dua pelayan (stabil jika ρ < 1).",
            "W: rata-rata waktu pelanggan berada di sistem (menunggu + dilayani).",
            "Wq: rata-rata waktu menunggu di antrian sebelum dilayani."
        ]

        return render_template(
            "result.html",
            interarrival=interarrival_val,
            service=service_val,
            manual=manual,
            steps_math=steps_math,
            explanation=explanation
        )

    except Exception as e:
        # Balik ke form dengan error
        return render_template(
            "index.html",
            error=str(e),
            interarrival=request.form.get("interarrival", ""),
            service=request.form.get("service", "")
        )

if __name__ == "__main__":
    app.run(debug=True)
