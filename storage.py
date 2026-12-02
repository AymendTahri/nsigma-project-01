import hashlib
import json
import os
from pathlib import Path
import time
from urllib import error as urlerror
from urllib import request as urlrequest
from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_IMAGE_SIZE = 10 * 1024 * 1024


def upload_image(file_storage) -> str:
    """
    Envoie un fichier image vers Cloudinary et retourne son URL sécurisée.
    Retourne 'default.jpg' si aucun fichier n'est fourni.
    """
    if not file_storage or not file_storage.filename:
        return "default.jpg"

    filename = (
        file_storage.filename.replace('"', "")
        .replace("\r", "")
        .replace("\n", "")
    )
    content_type = file_storage.mimetype or "application/octet-stream"
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise ValueError("Le fichier doit etre une image JPEG, PNG, WebP ou GIF.")

    file_bytes = file_storage.stream.read(MAX_IMAGE_SIZE + 1)
    if len(file_bytes) > MAX_IMAGE_SIZE:
        raise ValueError("La photo ne doit pas depasser 10 Mo.")

    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME", "").strip()
    api_key = os.getenv("CLOUDINARY_API_KEY", "").strip()
    api_secret = os.getenv("CLOUDINARY_API_SECRET", "").strip()

    if not (cloud_name and api_key and api_secret):
        raise RuntimeError(
            "Variables Cloudinary manquantes : CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET"
        )

    timestamp = str(int(time.time()))
    folder = os.getenv("CLOUDINARY_FOLDER", "lebonimag").strip()
    params_to_sign = f"folder={folder}&timestamp={timestamp}{api_secret}"
    signature = hashlib.sha1(params_to_sign.encode("utf-8")).hexdigest()

    boundary = "----LebonimagBoundary7MA4YWxkTrZu0gW"
    parts = []
    for name, value in [
        ("timestamp", timestamp),
        ("api_key", api_key),
        ("signature", signature),
        ("folder", folder),
    ]:
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode(
                "utf-8"
            )
        )

    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: {content_type}\r\n\r\n'.encode(
            "utf-8"
        )
        + file_bytes
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)

    url = f"https://api.cloudinary.com/v1_1/{cloud_name}/image/upload"
    req = urlrequest.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )

    try:
        with urlrequest.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            secure_url = payload.get("secure_url")
            if not secure_url:
                raise RuntimeError("Réponse Cloudinary invalide : secure_url absent.")
            return secure_url
    except urlerror.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Erreur Cloudinary ({exc.code}) : {detail}") from exc