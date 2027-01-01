from django import forms

from .models import Category, Post, Tag


class PostForm(forms.ModelForm):
    category_names = forms.CharField(
        label="Categories",
        required=False,
        max_length=1000,
        help_text="Separate multiple categories with commas.",
    )
    tag_names = forms.CharField(
        label="Tags",
        required=False,
        max_length=1000,
        help_text="Separate multiple tags with commas.",
    )

    class Meta:
        model = Post
        fields = ["title", "content"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["category_names"] = ", ".join(
                self.instance.categories.values_list("name", flat=True)
            )
            self.initial["tag_names"] = ", ".join(
                self.instance.tags.values_list("name", flat=True)
            )

    def clean_category_names(self):
        return self._parse_names(self.cleaned_data["category_names"], "category")

    def clean_tag_names(self):
        return self._parse_names(self.cleaned_data["tag_names"], "tag")

    @staticmethod
    def _parse_names(value, label):
        names = []
        seen = set()
        for raw_name in value.split(","):
            name = raw_name.strip()
            if not name:
                continue
            if len(name) > 100:
                raise forms.ValidationError(
                    f"Each {label} must be 100 characters or fewer."
                )
            normalized_name = name.casefold()
            if normalized_name not in seen:
                names.append(name)
                seen.add(normalized_name)
        return names

    @staticmethod
    def _get_or_create_names(model, names):
        items = []
        for name in names:
            item, _ = model.objects.get_or_create(
                name__iexact=name,
                defaults={"name": name},
            )
            items.append(item)
        return items

    def _save_taxonomy(self, post):
        post.categories.set(
            self._get_or_create_names(Category, self.cleaned_data["category_names"])
        )
        post.tags.set(self._get_or_create_names(Tag, self.cleaned_data["tag_names"]))

    def save(self, commit=True):
        post = super().save(commit=False)
        if commit:
            post.save()
            self.save_m2m()
            self._save_taxonomy(post)
        else:
            save_model_m2m = self.save_m2m

            def save_m2m():
                save_model_m2m()
                self._save_taxonomy(post)

            self.save_m2m = save_m2m
        return post
