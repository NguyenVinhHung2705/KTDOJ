from io import BytesIO

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from PIL import Image, PngImagePlugin

from apps.accounts.models import Avatar


def crop(size=(256, 256), color="teal"):
    output = BytesIO()
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Comment", "Private metadata")
    Image.new("RGBA", size, color).save(output, "PNG", pnginfo=metadata)
    return SimpleUploadedFile("avatar.png", output.getvalue(), "image/png")


class AvatarTests(TestCase):
    url = "/api/account/avatar/"

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("photo-owner")
        self.client.force_login(self.user)

    def upload(self, image, **extra):
        return self.client.post(self.url, {"user": self.user.pk, "image": image, **extra})

    def remove(self):
        return self.client.post(self.url, {"user": self.user.pk, "remove": True},
                                content_type="application/json")

    def test_replace_public_image_and_restore_default(self):
        guest = Client()

        def check_urls(url):
            self.assertEqual(self.client.get("/api/session/").json()["user"]["avatar_url"], url)
            profile = guest.get("/api/profile/photo-owner/").json()
            self.assertEqual(profile["avatar_url"], url)
            self.assertNotIn("image", profile)

        check_urls(None)
        url = self.upload(crop()).json()["avatar_url"]
        check_urls(url)
        response = guest.get(url)
        self.assertEqual(response["Content-Type"], "image/webp")
        self.assertIn("immutable", response["Cache-Control"])
        self.assertNotIn(b"Private metadata", response.content)
        with Image.open(BytesIO(response.content)) as photo:
            self.assertEqual((photo.format, photo.size), ("WEBP", (256, 256)))
        new_url = self.upload(crop(color="gold")).json()["avatar_url"]
        self.assertNotEqual(new_url, url)
        check_urls(new_url)
        self.assertEqual(Avatar.objects.count(), 1)
        self.assertEqual(guest.get(url).status_code, 404)
        self.assertIsNone(self.remove().json()["avatar_url"])
        check_urls(None)
        self.assertEqual(guest.get(new_url).status_code, 404)
        self.assertFalse(Avatar.objects.exists())

    def test_only_authenticated_owner_with_csrf_can_change(self):
        self.assertEqual(Client().post(self.url, {}).status_code, 403)
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.user)
        data = {"user": self.user.pk, "image": crop()}
        self.assertEqual(strict.post(self.url, data).status_code, 403)
        strict.get("/api/session/")
        response = strict.post(self.url, {"user": self.user.pk, "image": crop()},
                               HTTP_X_CSRFTOKEN=strict.cookies["csrftoken"].value)
        url = response.json()["avatar_url"]
        other = User.objects.create_user("photo-other")
        self.client.force_login(other)
        self.assertEqual(self.upload(crop()).status_code, 409)
        self.assertEqual(self.remove().status_code, 409)
        self.assertEqual(Client().get(url).status_code, 200)
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        self.assertEqual(Client().get(url).status_code, 404)

    def test_invalid_upload_does_not_overwrite_photo(self):
        url = self.upload(crop()).json()["avatar_url"]
        for invalid in [
            crop((2048, 64)), SimpleUploadedFile("x.png", b"<svg/>", "image/png"),
            SimpleUploadedFile("large.png", b"x" * 524289), [crop(), crop()], "invalid",
        ]:
            self.assertEqual(self.upload(invalid).status_code, 400)
        self.assertEqual(self.upload(crop(), remove="true").status_code, 400)
        self.assertEqual(self.client.get("/api/session/").json()["user"]["avatar_url"], url)
