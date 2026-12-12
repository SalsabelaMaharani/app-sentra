from flask import Flask, jsonify, request
import datetime
import os
import redis

app = Flask(__name__)
BUILD = os.getenv("BUILD_ID", "dev-local")


def _ambil_redis():
    klien = app.config.get("REDIS_KLIEN")
    if klien is not None:
        return klien
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "127.0.0.1"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        db=int(os.getenv("REDIS_DB", "0")),
        decode_responses=True,
    )


@app.route("/")
def index():
    return jsonify(
        service="sentra-digital-batamv2",
        status="running-v3",
        build=BUILD,
        time=datetime.datetime.now().isoformat(timespec="seconds"),
    )


@app.route("/health")
def health():
    return jsonify(status="ok"), 200


@app.route("/kunjungan/<halaman>", methods=["POST"])
def catat_kunjungan(halaman):
    r = _ambil_redis()
    kunci = f"sentra:kunjungan:{halaman}"
    total = r.incr(kunci)
    return jsonify({"halaman": halaman, "total": int(total)}), 200


@app.route("/kunjungan/<halaman>", methods=["GET"])
def baca_kunjungan(halaman):
    r = _ambil_redis()
    kunci = f"sentra:kunjungan:{halaman}"
    nilai = r.get(kunci)
    total = int(nilai) if nilai is not None else 0
    return jsonify({"halaman": halaman, "total": total}), 200


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
    )
