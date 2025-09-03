from django import forms

class ThreeTextblocksForm(forms.Form):
    textblock1 = forms.CharField(widget=forms.Textarea)
    textblock2 = forms.CharField(widget=forms.Textarea)
    textblock3 = forms.CharField(widget=forms.Textarea)

    def save(self, param):
        pass

class TextInputForm(forms.Form):
    text = forms.CharField(required=False, label='Eingabetext', widget=forms.Textarea(attrs={'rows':2, 'cols':60, 'class': 'form-control', 'id': ''}))