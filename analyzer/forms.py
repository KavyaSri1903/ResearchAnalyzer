from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from .models import ResearchAnalysis


MAX_FILE_SIZE = 10 * 1024 * 1024


# ============================================================
# REGISTRATION FORM
# ============================================================

class RegistrationForm(forms.Form):

    name = forms.CharField(
        max_length=150,
        strip=True
    )

    email = forms.EmailField()

    password = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

    def clean_email(self):

        email = self.cleaned_data["email"].strip().lower()

        validate_email(email)

        if User.objects.filter(
            username__iexact=email
        ).exists():

            raise ValidationError(
                "An account with this email already exists."
            )

        return email

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:

            self.add_error(
                "confirm_password",
                "Passwords do not match."
            )

        return cleaned_data

    def save(self):

        user = User.objects.create_user(

            username=self.cleaned_data["email"],

            email=self.cleaned_data["email"],

            password=self.cleaned_data["password"],

            first_name=self.cleaned_data["name"]

        )

        return user


# ============================================================
# LOGIN FORM
# ============================================================

class EmailLoginForm(forms.Form):

    email = forms.EmailField()

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    def clean(self):

        cleaned_data = super().clean()

        email = cleaned_data.get(
            "email",
            ""
        ).strip().lower()

        password = cleaned_data.get("password")

        if email and password:

            user = authenticate(
                username=email,
                password=password
            )

            if user is None:

                raise ValidationError(
                    "Enter a valid email and password."
                )

            if not user.is_active:

                raise ValidationError(
                    "This account is inactive."
                )

            cleaned_data["user"] = user

        return cleaned_data


# ============================================================
# RESEARCH ANALYSIS FORM
# ============================================================

class ResearchAnalysisForm(forms.ModelForm):

    class Meta:

        model = ResearchAnalysis

        fields = (
            "title",
            "uploaded_file",
            "source_text",
        )

        widgets = {

            "source_text": forms.Textarea(
                attrs={
                    "rows": 12,
                    "placeholder":
                        "Paste your research text here..."
                }
            ),

            "uploaded_file": forms.ClearableFileInput(
                attrs={
                    "accept":
                        ".pdf,.docx,.pptx,.txt"
                }
            ),
        }


    # ========================================================
    # FILE VALIDATION
    # ========================================================

    def clean_uploaded_file(self):

        uploaded_file = self.cleaned_data.get(
            "uploaded_file"
        )

        if uploaded_file:

            # Maximum file size: 10 MB
            if uploaded_file.size > MAX_FILE_SIZE:

                raise ValidationError(
                    "The file must be smaller than 10 MB."
                )


            # Get file extension
            filename = uploaded_file.name.lower()

            if "." in filename:

                extension = "." + filename.rsplit(
                    ".",
                    1
                )[1]

            else:

                extension = ""


            # ONLY these formats are allowed
            allowed_extensions = {
                ".pdf",
                ".docx",
                ".pptx",
                ".txt",
            }


            if extension not in allowed_extensions:

                raise ValidationError(
                    "Only PDF, DOCX, PPTX or TXT files are supported."
                )

            # Validate actual file content (MIME type validation)
            uploaded_file.seek(0)
            file_header = uploaded_file.read(4)
            uploaded_file.seek(0)

            # Check for PDF signature (%PDF)
            if extension == ".pdf":
                if not file_header.startswith(b'%PDF'):
                    raise ValidationError(
                        "The uploaded file is not a valid PDF."
                    )
            # Check for DOCX signature (PK - ZIP archive)
            elif extension == ".docx":
                if not file_header.startswith(b'PK'):
                    raise ValidationError(
                        "The uploaded file is not a valid DOCX file."
                    )
            # Check for PPTX signature (PK - ZIP archive)
            elif extension == ".pptx":
                if not file_header.startswith(b'PK'):
                    raise ValidationError(
                        "The uploaded file is not a valid PPTX file."
                    )
            # TXT files don't have a specific signature, so we skip validation


        return uploaded_file


    # ========================================================
    # REQUIRE FILE OR TEXT
    # ========================================================

    def clean(self):

        cleaned_data = super().clean()

        uploaded_file = cleaned_data.get(
            "uploaded_file"
        )

        source_text = cleaned_data.get(
            "source_text",
            ""
        )


        if (
            not uploaded_file
            and not source_text.strip()
        ):

            raise ValidationError(
                "Upload a PDF or paste research text to continue."
            )


        return cleaned_data