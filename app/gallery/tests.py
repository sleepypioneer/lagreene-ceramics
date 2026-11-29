from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from .models import Category, GalleryItem

small_image = (
    b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x05'
    b'\x04\x04\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00'
    b'\x02\x02\x44\x01\x00\x3b'
)


@override_settings(STORAGES={
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
        ),
    },
})
class GalleryItemTests(TestCase):
    def create_item(self, title, order, category=None):
        item = GalleryItem.objects.create(
            title=title,
            image=SimpleUploadedFile(
                'small.gif', small_image, content_type='image/gif'
            ),
            archive=False,
            artists_selection=False,
            my_order=order,
        )
        if category:
            item.categories.add(category)
        return item

    def test_items_with_highest_order_are_first(self):
        category = Category.objects.create(name='Bowls')
        self.create_item('Old item', 1, category)
        self.create_item('New item', 2, category)

        response = self.client.get(reverse('gallery'))

        self.assertQuerySetEqual(
            response.context['gallery'],
            GalleryItem.objects.order_by('-my_order', 'title'),
        )
        self.assertLess(
            response.content.index(b'New item'),
            response.content.index(b'Old item'),
        )

    def test_new_admin_item_goes_to_top_of_its_category(self):
        category = Category.objects.create(name='Vases')
        self.create_item('Existing item', 4, category)
        gallery_admin = admin.site._registry[GalleryItem]
        request = RequestFactory().get('/admin/gallery/galleryitem/add/')
        request.user = get_user_model()(is_staff=True, is_superuser=True)
        item = GalleryItem(
            title='Newest item',
            image=SimpleUploadedFile(
                'new.gif', small_image, content_type='image/gif'
            ),
            archive=False,
            artists_selection=True,
        )

        gallery_admin.save_model(request, item, form=None, change=False)
        item.categories.add(category)

        category_items = GalleryItem.objects.filter(categories=category)
        self.assertEqual(category_items[0], item)
        self.assertEqual(item.my_order, 5)
