from django.db import migrations


def reorder_gallery_items(apps, schema_editor):
    GalleryItem = apps.get_model("gallery", "GalleryItem")
    items = list(GalleryItem.objects.order_by("my_order", "title"))
    total = len(items)
    for index, item in enumerate(items):
        item.my_order = total - index
    if items:
        GalleryItem.objects.bulk_update(items, ["my_order"])


def restore_gallery_order(apps, schema_editor):
    GalleryItem = apps.get_model("gallery", "GalleryItem")
    items = list(GalleryItem.objects.order_by("-my_order", "title"))
    for new_order, item in enumerate(items, start=1):
        item.my_order = new_order
    if items:
        GalleryItem.objects.bulk_update(items, ["my_order"])


class Migration(migrations.Migration):
    dependencies = [
        ("gallery", "0005_alter_category_id"),
    ]

    operations = [
        migrations.RunPython(reorder_gallery_items, restore_gallery_order),
        migrations.AlterModelOptions(
            name="galleryitem",
            options={"ordering": ["-my_order", "title"]},
        ),
    ]
