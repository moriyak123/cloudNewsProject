"""
Image Model
Finds an image for a name/keywords:
1. Tries Cloudinary first
2. If missing, searches Pexels and uploads the result to Cloudinary
3. If everything fails, returns a fallback image URL
"""

import re

import cloudinary
import cloudinary.api
import cloudinary.exceptions
import cloudinary.uploader
import requests

from config import settings

# ------------------- Cloudinary Config -------------------
cloudinary.config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET,
)


class ImageService:
    PEXELS_URL = "https://api.pexels.com/v1/search"

    def __init__(self):
        # Fallback image in case all sources fail
        self.fallback_url = (
            "https://www.locate.co.il/Thumb/800/600/keepRatio/75/"
            "uploads/locations/1832536/746817_1494143978.jpg"
        )

    def sanitize_public_id(self, name: str):
        """
        Converts a name to a valid Cloudinary public_id.
        Replaces invalid characters with underscores and converts to lowercase.
        """
        return re.sub(r'[^a-zA-Z0-9_]', '_', name.lower())

    def get_image(self, name: str, keywords: list[str] = None):
        """
        Retrieves an image URL by name.
        :param name: The name of the image
        :param keywords: Optional keywords to refine the external search
        :return: URL of the image (the fallback URL if nothing else works)
        """
        public_id = self.sanitize_public_id(name)

        try:
            # ---------- Try to get the image from Cloudinary ----------
            info = cloudinary.api.resource(public_id)
            return info['secure_url']
        except cloudinary.exceptions.NotFound:
            # ---------- Not found: search Pexels and upload to Cloudinary ----------
            url = self._search_external_image(name, keywords)
            if url:
                try:
                    upload_result = cloudinary.uploader.upload(url, public_id=public_id)
                    return upload_result['secure_url']
                except Exception as e:
                    print("Cloudinary upload failed:", e)
        except Exception as e:
            print("Cloudinary error:", e)

        # ---------- Fallback if all else fails ----------
        return self.fallback_url

    def _search_external_image(self, name, keywords=None):
        """
        Searches Pexels using the name and optional keywords.
        :return: URL of the first image found, or None
        """
        query = name
        if keywords:
            query += " " + " ".join(keywords)

        headers = {"Authorization": settings.PEXELS_API_KEY}
        params = {"query": query, "per_page": 1}

        try:
            r = requests.get(self.PEXELS_URL, headers=headers, params=params, timeout=10)
            data = r.json()
            photos = data.get("photos", [])
            if photos:
                return photos[0]["src"]["medium"]
        except Exception as e:
            print("Image search error:", e)

        return None
