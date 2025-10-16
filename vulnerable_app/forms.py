
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile, BlogPost, Comment, FileUpload, SecretData


class VulnerableUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=False)
    ssn = forms.CharField(max_length=11, required=False, label='Social Security Number')
    credit_card = forms.CharField(max_length=19, required=False, label='Credit Card Number')
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 'ssn', 'credit_card')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # VULNERABILITY: Storing sensitive data in plain text
            UserProfile.objects.create(
                user=user,
                ssn=self.cleaned_data['ssn'],
                credit_card=self.cleaned_data['credit_card']
            )
        return user


class VulnerableBlogPostForm(forms.ModelForm):
           
    class Meta:
        model = BlogPost
        fields = ['title', 'content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # VULNERABILITY: No input validation or sanitization
        self.fields['title'].required = False
        self.fields['content'].required = False


class VulnerableCommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ['author_name', 'content', 'email']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 5}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # VULNERABILITY: No input validation
        self.fields['author_name'].required = False
        self.fields['content'].required = False
        self.fields['email'].required = False


class VulnerableFileUploadForm(forms.ModelForm):

    class Meta:
        model = FileUpload
        fields = ['file', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].required = True
        self.fields['description'].required = False


class VulnerableXMLForm(forms.Form):

    xml_data = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 10, 'cols': 80}),
        label='XML Data',
        help_text='Enter XML data to process (WARNING: This is vulnerable to XXE attacks!)'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['xml_data'].required = False


class VulnerableSQLForm(forms.Form):

    sql_query = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 5, 'cols': 80}),
        label='SQL Query',
        help_text='WARNING: This allows arbitrary SQL execution!'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sql_query'].required = True


class VulnerableSearchForm(forms.Form):

    query = forms.CharField(
        max_length=100,
        label='Search Query',
        help_text='Search for users (WARNING: This is vulnerable to SQL injection!)'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['query'].required = False


class VulnerableSecretForm(forms.ModelForm):
    class Meta:
        model = SecretData
        fields = ['secret_key', 'secret_value', 'is_public']
        widgets = {
            'secret_value': forms.Textarea(attrs={'rows': 5}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['secret_key'].required = True
        self.fields['secret_value'].required = True
        self.fields['is_public'].required = False
