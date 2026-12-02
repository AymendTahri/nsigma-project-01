from io import BytesIO
import unittest
from unittest.mock import patch

from werkzeug.datastructures import FileStorage

import app as app_module
import storage


class ReadTrackingStream:
    def __init__(self, content=b""):
        self.content = content
        self.read_sizes = []

    def read(self, size=-1):
        self.read_sizes.append(size)
        if size < 0:
            return self.content
        return self.content[:size]


class StorageUploadTests(unittest.TestCase):
    def test_invalid_mime_is_rejected_without_reading_file(self):
        stream = ReadTrackingStream(b"not an image")
        upload = FileStorage(
            stream=stream,
            filename="document.txt",
            content_type="text/plain",
        )

        with self.assertRaises(ValueError):
            storage.upload_image(upload)

        self.assertEqual(stream.read_sizes, [])

    def test_oversized_file_is_read_only_up_to_limit_plus_one(self):
        stream = ReadTrackingStream(b"x" * (storage.MAX_IMAGE_SIZE + 1))
        upload = FileStorage(
            stream=stream,
            filename="photo.jpg",
            content_type="image/jpeg",
        )

        with self.assertRaises(ValueError):
            storage.upload_image(upload)

        self.assertEqual(stream.read_sizes, [storage.MAX_IMAGE_SIZE + 1])

    def test_missing_file_uses_default_image(self):
        self.assertEqual(storage.upload_image(None), "default.jpg")


class ApplicationFixTests(unittest.TestCase):
    def setUp(self):
        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()
        with self.client.session_transaction() as session:
            session["user_id"] = 1

    def test_create_announcement_without_photo(self):
        with (
            patch.object(app_module.storage, "upload_image", return_value="default.jpg"),
            patch.object(app_module.crud, "create_annonce") as create_annonce,
        ):
            response = self.client.post(
                "/ajouter",
                data={
                    "title": "Lampe",
                    "city": "Grenoble",
                    "price": "10",
                    "description": "En bon état.",
                },
            )

        self.assertEqual(response.status_code, 302)
        create_annonce.assert_called_once()
        self.assertEqual(create_annonce.call_args.kwargs["image_filename"], "default.jpg")

    def test_create_and_update_show_image_validation_errors(self):
        error_message = "Le fichier doit etre une image JPEG, PNG, WebP ou GIF."
        with (
            patch.object(
                app_module.storage,
                "upload_image",
                side_effect=ValueError(error_message),
            ),
            patch.object(app_module.crud, "create_annonce") as create_annonce,
        ):
            create_response = self.client.post(
                "/ajouter",
                data={
                    "title": "Lampe",
                    "city": "Grenoble",
                    "price": "10",
                    "description": "En bon état.",
                    "image": (BytesIO(b"not an image"), "photo.txt", "text/plain"),
                },
            )

        with (
            patch.object(
                app_module.crud,
                "get_annonce",
                return_value={
                    "id": 12,
                    "user_id": 1,
                    "title": "Lampe",
                    "price": 10,
                    "city": "Grenoble",
                    "description": "En bon état.",
                    "is_sold": 0,
                    "image_filename": None,
                },
            ),
            patch.object(
                app_module.storage,
                "upload_image",
                side_effect=ValueError(error_message),
            ),
            patch.object(app_module.crud, "update_annonce") as update_annonce,
        ):
            update_response = self.client.post(
                "/annonce/12/modifier",
                data={
                    "title": "Lampe",
                    "city": "Grenoble",
                    "price": "10",
                    "description": "En bon état.",
                    "image": (BytesIO(b"not an image"), "photo.txt", "text/plain"),
                },
            )

        self.assertEqual(create_response.status_code, 200)
        self.assertIn(error_message.encode(), create_response.data)
        create_annonce.assert_not_called()
        self.assertEqual(update_response.status_code, 200)
        self.assertIn(error_message.encode(), update_response.data)
        update_annonce.assert_not_called()

    def test_delete_from_my_announcements_returns_to_that_page(self):
        with patch.object(app_module.crud, "delete_annonce"):
            response = self.client.post(
                "/annonce/12/supprimer",
                data={"return_to": "mes_annonces"},
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/mes_annonces")

    def test_seller_page_is_public_and_shows_only_public_profile_data(self):
        public_user = {"id": 7, "name": "Camille"}
        with (
            patch.object(app_module.crud, "get_public_user", return_value=public_user),
            patch.object(app_module.crud, "get_user_annonces", return_value=[]),
        ):
            response = self.client.get("/vendeur/7")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Camille", response.data)
        self.assertNotIn(b"email", response.data.lower())

    def test_announcement_links_to_its_seller(self):
        annonce = {
            "id": 12,
            "user_id": 7,
            "title": "Lampe",
            "price": 10,
            "city": "Grenoble",
            "description": "En bon état.",
            "image_filename": None,
            "is_sold": 0,
            "author_name": "Camille",
            "author_email": None,
            "created_at": None,
        }
        with patch.object(app_module.crud, "get_annonce", return_value=annonce):
            response = self.client.get("/annonce/12")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'href="/vendeur/7"', response.data)


if __name__ == "__main__":
    unittest.main()
